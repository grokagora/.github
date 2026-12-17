"""Reproduce the 47 late-date scores directly from the common aligned grids.

Run after preparing the test data. Only NumPy and the standard library are
needed. This checks the frozen rule, independently of training and scoring
code. It shares the NASA dates, sample alignment and missing-block mask.
It cannot validate the original file retrieval, station clocks, training
search, runtime measurements or physical source of the signals.
"""

import csv
import hashlib
from datetime import datetime
from pathlib import Path
from statistics import median, quantiles

import numpy as np

HERE = Path(__file__).parent
SITES = (14, 15, 16)
ALMANAC = "fb893c077798230ce5fd8e74edad2bce557a34ba8a702cf4f79d12b31db8b1e7"
GRIDS = "f7bec80fa812e8e713c6ba8dc7865a8f71aae0e58e31e35e59aa67100013b351"


def percentile(values):
    if not values:
        return None
    if len(values) == 1:
        return values[0]
    return quantiles(values, n=5, method="inclusive")[-1]


def contrast(slots):
    # Half-hour midpoints at ±1.25, ±1.75 and ±2.25 hours.
    wings = [v for v in slots[7:10] + slots[14:17] if v is not None]
    outer = [v for v in slots[:6] + slots[18:] if v is not None]
    if not wings or not outer:
        return 0.0
    a, b = median(wings), median(outer)
    return (a - b) / (a + b + 1e-8)


def observe(stamp, site, checksum):
    file = HERE / ".raw" / f"{stamp:%Y-%j}-{site}.npy"
    # In almanac order, then station order, hash each filename and binary digest.
    checksum.update(file.name.encode("ascii"))
    checksum.update(hashlib.sha256(file.read_bytes()).digest())
    data = np.load(file, allow_pickle=False)
    if data.shape != (4320, 530) or data.dtype != np.float32:
        raise ValueError(f"{file.name} is not a float32 aligned trace")
    alive = np.isfinite(data).all(axis=1)
    if (alive != ~np.isnan(data).all(axis=1)).any():
        raise ValueError(f"Mixed coverage in a block of {file.name}")
    good = alive & (data.min(axis=1) < data.max(axis=1))
    middle = int(good[1080:3240].sum())
    outer = int(good.sum() - middle)
    if min(middle, outer) < 1080:
        return middle, outer, None
    slots = []
    for h in range(24):
        diff = []
        for m in range(30):
            block = h * 180 + m * 6 + 3
            if good[block]:
                row = data[block]
                diff.append(abs(float(row[51]) - float(row[0])))
        slots.append(percentile(diff))
    return middle, outer, contrast(slots)


def predict():
    traces, dates = [], []
    checksum = hashlib.sha256()
    if hashlib.sha256((HERE / "moons.csv").read_bytes()).hexdigest() != ALMANAC:
        raise ValueError("Full moon table changed")
    with (HERE / "moons.csv").open() as fp:
        for record in csv.DictReader(fp):
            stamp = datetime.fromisoformat(record["full_moon_ut"])
            if stamp.year < 1974:
                continue
            day = stamp.date().isoformat()
            scores = []
            for site in SITES:
                mid, edge, score = observe(stamp, site, checksum)
                traces.append((day, site, mid, edge, score))
                if score is not None:
                    scores.append(score)
            if len(scores) < 2:
                raise ValueError(f"Fewer than two qualifying sites on {day}")
            dates.append((day, len(scores), median(scores), record["kind"]))
    if len(dates) != 47 or len(traces) != 141:
        raise ValueError("Unexpected late sample size")
    if checksum.hexdigest() != GRIDS:
        raise ValueError(f"Aligned inputs changed, got {checksum.hexdigest()}")
    dates.sort(key=lambda x: (-x[2], x[0]))
    return traces, dates


def compare(name, expected):
    with (HERE / name).open() as fp:
        actual = [r for r in csv.DictReader(fp) if r.get("method", "search") == "search"]
    for row, wanted in zip(actual, expected, strict=True):
        if row != wanted:
            raise ValueError(f"{name} expected {wanted}, got {row}")


def main():
    traces, dates = predict()
    sites, coverage, ranking = {}, [], []
    for day, site, mid, edge, value in traces:
        usable = value is not None
        coverage.append(dict(day=day, station=str(site), inner=str(mid), outer=str(edge),
                             eligible=str(int(usable))))
        row = sites.setdefault(day, dict(method="search", day=day))
        row[f"s{site}"] = f"{value:.8f}" if usable else ""
    for rank, (day, count, value, kind) in enumerate(dates, 1):
        ranking.append(dict(method="search", day=day, kind=kind, stations=str(count),
                            score=f"{value:.8f}", rank=str(rank)))
    compare("test_coverage.csv", coverage)
    compare("test_sites.csv", sites.values())
    compare("test_ranks.csv", ranking)
    n = sum(value is not None for *_, value in traces)
    print(f"Matched {len(traces)} coverage rows, {n} site scores and {len(dates)} ranked dates.")
    print("First four dates", *(row["day"] for row in ranking[:4]))
    print("Total eclipse ranks", *(row["rank"] for row in ranking if row["kind"] == "T"))
    print("Shared aligned grid SHA-256", GRIDS)


if __name__ == "__main__":
    main()
