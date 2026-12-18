"""Estimate six-hour Apollo statistics with 60 contiguous or distributed blocks."""

import argparse
import hashlib
from datetime import datetime, timedelta

import numpy as np
from heat import EPOCH, YEAR
from obspy import UTCDateTime, read
from raw import HERE, fetch
from receivers import read as records
from receivers import save

OFFSETS = (-2, -1, 0, 1, 2)
QUANTILES = (0.1, 0.5)


def samples(center, path, station="S15"):
    values = np.full(2160, np.nan)
    start = UTCDateTime(center) - 10800
    if not path.stat().st_size:
        return values
    for trace in read(str(path), format="MSEED"):
        if (trace.stats.station, trace.stats.channel, trace.stats.sampling_rate) != (station, "SHZ", 53):
            raise ValueError(f"Unexpected data {trace.id}")
        n = len(trace) // 530
        blocks = trace.data[: n * 530].reshape(n, 530)
        pairs = (blocks[:, :-1] != -1) & (blocks[:, 1:] != -1)
        delta = np.where(pairs, np.diff(blocks.astype(float), axis=1), 0)
        size = pairs.sum(1)
        peak = np.max(abs(delta), axis=1)
        idx = np.arange(n) + int(np.floor(((trace.stats.starttime - start) + 5) / 10))
        good = (size >= 390) & (peak > 0) & (peak <= 8) & (idx >= 0) & (idx < len(values))
        if np.any(np.isfinite(values[idx[good]])):
            raise ValueError("Overlapping ten-second blocks")
        values[idx[good]] = np.sqrt((delta[good] ** 2).sum(1) / size[good])
    return values


def estimates(matrix):
    ok = np.isfinite(matrix).sum(1) >= 30
    est = np.full((2, 36), np.nan)
    if ok.any():
        est[:, ok] = np.nanquantile(matrix[ok], QUANTILES, axis=1)
    return est


def windows(day, offset, station="S15"):
    center = datetime.fromisoformat(day) + timedelta(days=offset)
    path = fetch(center, station)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    a = samples(center, path, station)
    count = int(np.isfinite(a).sum())
    scores = np.full((2, 2, 36), np.nan)
    numbers = [day, offset, count]
    if count >= 1080:
        scores = np.stack([estimates(a.reshape(36, 60)), estimates(a.reshape(60, 36).T)])
    available = np.isfinite(scores[:, 0])
    paired = available.all(0)
    numbers.extend([*available.sum(1), paired.sum()])
    for k, q in enumerate(QUANTILES):
        if not paired.any():
            numbers.extend([""] * 3)
            continue
        target = np.nanquantile(a, q)
        error = np.median(abs(np.log(scores[:, k, paired] / target)), axis=1)
        numbers.extend(np.round([target, *error], 9))
    scores[:, :, ~paired] = np.nan
    x = np.cos((center - EPOCH).total_seconds() * 2 * np.pi / (86400 * YEAR))
    return numbers + [digest], scores, x, a


def compare(offset, rows):
    numbers, values, cosine, _ = zip(*rows)
    n = np.array([r[2] for r in numbers])
    coverage = np.array([r[3:6] for r in numbers])
    usable = coverage[:, 2] > 0
    x = np.array(cosine)
    for k, name in enumerate(("p10", "p50")):
        errors = np.array([r[7 + 3 * k : 9 + 3 * k] for r in numbers if r[5]], dtype=float)
        versions = []
        for i, pair in enumerate(np.stack(values)[:, :, k, :].transpose(2, 0, 1)):
            ok = np.isfinite(pair).all(1)
            y = np.log(pair[ok])
            slope = np.linalg.lstsq(np.column_stack([np.ones(ok.sum()), x[ok]]), y, rcond=None)[0][1]
            versions.append([offset, name, i, int(ok.sum()), *np.round(np.expm1(slope * 2) * 100, 5)])
        wins = int((errors[:, 1] < errors[:, 0]).sum())
        ties = int((errors[:, 1] == errors[:, 0]).sum())
        stats = [
            offset,
            name,
            int((n >= 1080).sum()),
            int(usable.sum()),
            *coverage.sum(0),
            wins,
            ties,
            *np.round(np.median(errors, axis=0), 7),
        ]
        yield stats, versions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    dates = [r["utc"] for r in records(HERE / "midnights.csv")]
    log, report, phases = [], [], []
    for offset in OFFSETS:
        rows = [windows(d, offset) for d in dates]
        log.extend(r[0] for r in rows)
        for stats, versions in compare(offset, rows):
            report.append(stats)
            phases.extend(versions)
    save(
        "sampling.csv",
        [
            "utc",
            "offset_d",
            "blocks",
            "contiguous",
            "spread",
            "paired",
            "p10",
            "contiguous10",
            "spread10",
            "p50",
            "contiguous50",
            "spread50",
            "sha256",
        ],
        log,
        check,
    )
    save(
        "sampling_scores.csv",
        [
            "offset_d",
            "outcome",
            "covered",
            "eligible",
            "contiguous",
            "spread",
            "paired",
            "spread_wins",
            "ties",
            "median_contiguous",
            "median_spread",
        ],
        report,
        check,
    )
    save(
        "schedules.csv",
        ["offset_d", "outcome", "version", "n", "contiguous_pct", "spread_pct"],
        phases,
        check,
    )
