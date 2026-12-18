"""Test a fixed early/late cutoff at other distances from lunar midnight."""

from datetime import datetime, timedelta
from hashlib import sha256

import numpy as np
from clock_io import HERE, rows, save, utc
from clock_reading import CUT, hour
from forecast import YEAR, day, design, fit, rmse
from obspy import Stream, UTCDateTime, read
from raw import fluctuations

OFFSETS = (-5, -4.5, -3.5, -3, -2, -1, 1, 2, 3, 3.5, 4.5, 5)
METHODS = ("hour", "middle", "spread")


def clips(stream, center):
    start = center - 1800
    yield stream.slice(start, center + 1800, nearest_sample=False)
    yield stream.slice(center - 300, center + 300, nearest_sample=False)
    spread = Stream()
    for seconds in range(25, 3600, 60):
        t = start + seconds
        spread += stream.slice(t, t + 10, nearest_sample=False)
    yield spread


def record(date, offset, known):
    center = datetime.fromisoformat(date) + timedelta(days=offset)
    if abs(offset) in (3, 3.5, 4.5):
        path = hour(center)
    else:
        folder = HERE / ".raw"
        if abs(offset) == 5:
            folder /= "drop"
        path = folder / f"{center:%Y-%j}.mseed"
    digest = sha256(path.read_bytes()).hexdigest()
    if (date, offset) in known and digest != known[date, offset]:
        raise ValueError(f"Different source {path.name}")
    stream = read(str(path), format="MSEED") if path.stat().st_size else Stream()
    records = []
    for method, clip in zip(METHODS, clips(stream, UTCDateTime(center)), strict=True):
        _, values, clean = fluctuations(clip, "S15")
        need = 180 if method == "hour" else 30
        score = label = correct = ""
        if len(values) >= need:
            score = np.median(values)
            label = "early" if score > CUT else "late"
            correct = int((score > CUT) == (offset < 0))
        screened = np.median(clean) if len(clean) >= need else ""
        records.append(
            [
                date,
                offset,
                center.isoformat(),
                method,
                len(values),
                score,
                label,
                correct,
                digest,
                len(clean),
                screened,
            ]
        )
    return records


def compare(records):
    for offset in OFFSETS:
        valid = [r for r in records if r[1] == offset and r[7] != ""]
        methods = {k: {r[0]: r for r in valid if r[3] == k} for k in METHODS}
        common = methods["middle"].keys() & methods["spread"].keys()
        for name, group in methods.items():
            n = len(group)
            correct = sum(r[7] for r in group.values())
            score = np.median([r[5] for r in group.values()])
            paired = sum(group[d][7] for d in common) if name != "hour" else ""
            yield [
                offset,
                name,
                n,
                correct,
                correct / n,
                score,
                len(common) if paired != "" else "",
                paired,
            ]


def seasonal(records, column):
    anchor = day("1972-02-01")
    for offset in OFFSETS:
        valid = [r for r in records if r[1] == offset and r[3] == "hour" and r[column] != ""]
        train = np.array([r[0] < "1975" for r in valid])
        t = np.array([day(r[2]) for r in valid])
        y = np.array([r[column] for r in valid])
        x = np.cos((t - anchor) * (2 * np.pi / YEAR))
        slope = fit(np.column_stack([np.ones(len(t)), x]), np.log(y))[1]
        errors = [rmse(y[~train] - y[train].mean())]
        for period in (YEAR, 354.367):
            basis = design(t, period)
            pred = basis[~train] @ fit(basis[train], y[train])
            errors.append(rmse(y[~train] - pred))
        yield [offset, len(y), int(train.sum()), int((~train).sum()), 100 * np.expm1(2 * slope), *errors]


def main():
    known = {(r["utc"], int(r["offset_d"])): r["sha256"] for r in rows("sampling.csv")}
    known.update({(r["utc"], int(r["offset"])): r["sha256"] for r in rows("drop_native.csv")})
    original = {
        (r["midnight_utc"], float(r["offset"]), int(r["minutes"])): r for r in rows("clock_readings.csv")
    }
    records = []
    for offset in OFFSETS:
        for date in utc:
            measured = record(str(date), offset, known)
            if abs(offset) == 4.5:
                for r, minutes in zip(measured[:2], (60, 10), strict=True):
                    prior = original[date, offset, minutes]
                    if (
                        r[8] != prior["sha256"]
                        or str(r[7]) != prior["correct"]
                        or r[4] != int(prior["blocks"])
                    ):
                        raise ValueError(f"Clock replay failed at {date} offset {offset}")
            records.extend(measured)
    save(
        "dial.csv",
        "midnight offset center method blocks score label correct sha256 clean_blocks clean_score",
        records,
    )
    save(
        "dial_scores.csv",
        "offset method n correct accuracy median common paired_right",
        compare(records),
    )
    fields = "offset n train later feb_pct mean_rmse year_rmse lunar_rmse"
    save("dial_season.csv", fields, seasonal(records, 5))
    save("dial_clean.csv", fields, seasonal(records, 10))


if __name__ == "__main__":
    main()
