"""Replay the one-second sampling and seasonal transfer tests in minute-test.md."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256
from typing import NamedTuple

import numpy as np
from clock_io import rows, save, utc
from clock_reading import CUT, hour
from dial import clips
from forecast import YEAR, day, design, fit
from obspy import Stream, UTCDateTime, read
from raw import fluctuations

OFFSETS = (-4, 4)
SCHEDULES = {"spread": range(-1770, 1800, 60), "continuous": range(-30, 30)}
CONTROLS = ("hour", "middle", "spread10")


class Reading(NamedTuple):
    midnight: str
    offset: int
    center: str
    method: str
    blocks: int
    score: float | str
    label: str
    correct: int | str
    sha256: str
    clean_blocks: int | str
    clean_score: float | str


def seconds(stream, center, starts):
    samples = np.full((len(starts), 53), -1.0)
    filled = np.zeros(len(starts), dtype=bool)
    for tr in stream:
        if (tr.stats.station, tr.stats.channel, tr.stats.sampling_rate) != ("S15", "SHZ", 53):
            raise ValueError(f"Unexpected channel or rate in {tr.id}")
        # Ceil to the first sample on or after each UTC boundary without rounding timestamps.
        origin = -((tr.stats.starttime.ns - center.ns) * 53 // 1_000_000_000)
        indices = origin + np.asarray(starts) * 53
        take = ~filled & (indices >= 0) & (indices + 53 <= len(tr))
        samples[take] = tr.data[indices[take, None] + np.arange(53)]
        filled |= take
    valid = samples != -1
    adjacent = valid[:, :-1] & valid[:, 1:]
    pairs = adjacent.sum(axis=1)
    delta = np.diff(samples) * adjacent
    rms = np.sqrt((delta**2).sum(axis=1) / np.maximum(pairs, 1))
    pairs[~filled] = -1
    return pairs, rms


def measure(pair):
    date, offset = pair
    when = datetime.fromisoformat(date) + timedelta(days=offset)
    center = UTCDateTime(when)
    path = hour(when)
    digest = sha256(path.read_bytes()).hexdigest()
    stream = read(str(path), format="MSEED") if path.stat().st_size else Stream()
    readings, coverage = [], []

    def record(method, values, clean=None):
        minimum = 180 if method == "hour" else 30
        score = label = correct = ""
        if len(values) >= minimum:
            score = np.median(values)
            label = "early" if score > CUT else "late"
            correct = int((score > CUT) == (offset < 0))
        n_clean = len(clean) if clean is not None else ""
        screened = np.median(clean) if clean is not None and len(clean) >= minimum else ""
        readings.append(
            Reading(
                date,
                offset,
                when.isoformat(),
                method,
                len(values),
                score,
                label,
                correct,
                digest,
                n_clean,
                screened,
            )
        )

    for method, starts in SCHEDULES.items():
        pairs, rms = seconds(stream, center, starts)
        keep = (pairs >= 39) & (rms > 0)
        record(method, rms[keep])
        # Follow-up only: allow one fewer valid pair, keeping all other rules fixed.
        record(method + "38", rms[(pairs >= 38) & (rms > 0)])
        coverage.append(
            [
                date,
                offset,
                method,
                keep.sum(),
                (pairs == 38).sum(),
                ((pairs >= 0) & (pairs < 38)).sum(),
                ((pairs >= 39) & (rms == 0)).sum(),
                (pairs < 0).sum(),
                (pairs[8:] == pairs[:-8]).sum(),
            ]
        )
    for method, clip in zip(CONTROLS, clips(stream, center), strict=True):
        _, values, clean = fluctuations(clip, "S15")
        record(method, values, clean if method == "hour" else None)
    return readings, coverage


def compare(records):
    by_method = {}
    for r in records:
        by_method.setdefault(r.method, {})[r.midnight, r.offset] = r
    for suffix in ("", "38"):
        methods = tuple(m + suffix for m in SCHEDULES)
        spread, continuous = (by_method[m] for m in methods)
        matched = {k for k in spread if min(spread[k].blocks, continuous[k].blocks) >= 30}
        groups = {
            "all": spread.keys(),
            "matched": matched,
            "equal_count": {k for k in matched if spread[k].blocks == continuous[k].blocks},
            "both60": {k for k in matched if min(spread[k].blocks, continuous[k].blocks) == 60},
            "paired_nights": {(d, o) for d, o in matched if (d, -o) in matched},
        }
        for group, keys in groups.items():
            include_controls = not suffix and group in ("all", "matched", "paired_nights")
            for method in methods + (CONTROLS if include_controls else ()):
                yield from summarize(group, method, [by_method[method][k] for k in keys])


def summarize(group, method, readings):
    for side in (*OFFSETS, "pooled"):
        pool = [r for r in readings if side == "pooled" or r.offset == side]
        valid = [r for r in pool if r.label]
        n = len(valid)
        right = sum(r.correct for r in valid)
        scores = np.quantile([r.score for r in valid], [0, 0.5, 1]) if n else [""] * 3
        yield [
            group,
            method,
            side,
            len(pool),
            n,
            right,
            len(pool) - n,
            n - right,
            right / n if n else "",
            *scores,
        ]


def forecast(records):
    prior = [
        r
        for r in rows("quiet.csv")
        if r["utc"] < "1975"
        and r["offset_d"] == "0"
        and r["minutes"] == "360"
        and r["screen"] == "clean"
        and int(r["blocks"]) >= 1080
    ]
    t = np.array([day(r["utc"]) for r in prior])
    y = np.log([float(r["p50"]) for r in prior])
    slopes = {p: fit(design(t, p), y)[1:] for p in (YEAR, 354.367)}
    errors = []
    total_train = 0
    for side in OFFSETS:
        valid = [r for r in records if r.offset == side and r.clean_score != ""]
        train = np.array([r.midnight < "1975" for r in valid])
        times = np.array([day(r.center) for r in valid])
        log = np.log([r.clean_score for r in valid])
        residuals = [log - log[train].mean()]
        for period, coefficients in slopes.items():
            adjusted = log - design(times, period)[:, 1:] @ coefficients
            residuals.append(adjusted - adjusted[train].mean())
        error = np.column_stack(residuals)[~train]
        errors.append(error)
        total_train += train.sum()
        yield [side, len(prior), train.sum(), len(error), *np.sqrt(np.mean(error**2, axis=0))]
    pooled = np.vstack(errors)
    yield ["pooled", len(prior), total_train, len(pooled), *np.sqrt(np.mean(pooled**2, axis=0))]


def main():
    records, coverage = [], []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for values, audit in pool.map(measure, [(d, o) for d in utc for o in OFFSETS]):
            records.extend(values)
            coverage.extend(audit)
    save("minute.csv", " ".join(Reading._fields), records)
    save(
        "minute_coverage.csv",
        "midnight offset method accepted one_short fewer_pairs flat fragmented matches_lag8",
        coverage,
    )
    save(
        "minute_scores.csv",
        "group method offset total n right missing wrong accuracy min_score median_score max_score",
        compare(records),
    )
    save(
        "minute_forecast.csv",
        "offset midnight_train train test mean_log_rmse annual_log_rmse lunar12_log_rmse",
        forecast(records),
    )


if __name__ == "__main__":
    main()
