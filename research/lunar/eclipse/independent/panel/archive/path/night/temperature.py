"""Compare the seismometer thermometer and station readings near local midnight."""

import csv
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median
from struct import Struct

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
import shield_raw

FRAME = Struct(">III28xII24x")
KEYS = ["sensor", "AT1", "AT2", "AE8"]
ORIGIN = datetime(1972, 2, 1)


def channels(row):
    t = datetime.fromisoformat(row["utc"])
    dt = (t - datetime(t.year - 1, 12, 31)).total_seconds() * 1000
    data = defaultdict(list)
    with shield_raw.fetch(row).open("rb") as fp:
        while block := fp.read(19456):
            kind, site, _, _, year, fmt, _, flags = shield_raw.HEADER.unpack_from(block)
            if (kind, site, fmt) != (1, 15, 0) or year != t.year:
                raise ValueError(f"Bad record in {row['file']}")
            for i, (high, low, sync, hk, words) in enumerate(FRAME.iter_unpack(memoryview(block)[16:])):
                ms = ((high & 0x7FFFFFFF) << 4) + (low >> 28)
                if not dt - 10800000 <= ms < dt + 10800000 or shield_raw.invalid(
                    flags, i, high, low, sync, 0
                ):
                    continue
                frame = (sync >> 1) & 127
                if frame >= 90:
                    continue
                if frame % 2:
                    data["sensor"].append((words >> 11) & 1023)
                if frame in shield_raw.COMMON and hk >> 22 <= 255:
                    data[shield_raw.COMMON[frame]].append(hk >> 22)
    return [len(data[k]) for k in KEYS] + [median(data[k]) if data[k] else None for k in KEYS]


def main():
    with (HERE / "midnights.csv").open() as fp:
        level = {r["utc"]: float(r["median_rms"]) for r in csv.DictReader(fp)}
    results = []
    with (HERE / "thermal.csv").open() as fp:
        for row in csv.DictReader(fp):
            utc = row["utc"]
            results.append([utc, level[utc], *channels(row)])
    with (HERE / "temperatures.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["utc", "rms", *(f"n_{k}" for k in KEYS), *KEYS])
        out.writerows(results)
    usable = [r for r in results if r[2] >= 5400 and min(r[3:6]) >= 120]
    days = np.array([(datetime.fromisoformat(r[0]) - ORIGIN) / timedelta(days=1) for r in usable])
    cosine = np.cos(2 * np.pi * days / 365.2422)
    y = np.log10([r[1] for r in usable])
    print("usable", len(y), "cosine r", np.corrcoef(cosine, y)[0, 1])
    for lower in (1, 500):
        mask = np.array([r[6] >= lower for r in usable])
        x = np.array([r[6] for r in usable])[mask]
        z = np.column_stack([np.ones(len(x)), x])
        a = np.column_stack([cosine, y])[mask]
        residual = a - z @ np.linalg.lstsq(z, a, rcond=None)[0]
        print("sensor minimum", lower, len(x), "partial cosine", np.corrcoef(residual.T)[0, 1])
    for j, key in enumerate(KEYS):
        x = np.array([r[6 + j] for r in usable])
        print(key, x.min(), x.max(), "distinct", len(set(x)))
        if np.ptp(x):
            z = np.column_stack([np.ones(len(y)), x])
            a = np.column_stack([cosine, y])
            residual = a - z @ np.linalg.lstsq(z, a, rcond=None)[0]
            print(
                key,
                "r with RMS log",
                np.corrcoef(x, y)[0, 1],
                "partial cosine",
                np.corrcoef(residual.T)[0, 1],
            )


if __name__ == "__main__":
    main()
