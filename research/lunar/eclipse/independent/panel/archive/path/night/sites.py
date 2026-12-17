"""Measure the short-period channel at three sites in simultaneous six-hour windows."""

import csv
import hashlib
from datetime import datetime
from itertools import combinations
from pathlib import Path

import numpy as np
from obspy import read

from heat import EPOCH, YEAR, corr, fit
from raw import fetch, fluctuations

HERE = Path(__file__).resolve().parent
SITES = ("S14", "S15", "S16")


def measure(path, site):
    stream = read(str(path), format="MSEED") if path.stat().st_size else []
    _, rms, clean = fluctuations(stream, site)
    return [v for a in (rms, clean) for v in (len(a), round(float(np.median(a)), 9) if a else "")]


def results():
    with (HERE / "midnights.csv").open() as fp:
        for record in csv.DictReader(fp):
            stamp = record["utc"]
            for site in SITES:
                if site == "S16" and stamp < "1972-04-22":
                    continue
                path = fetch(datetime.fromisoformat(stamp), site)
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                values = measure(path, site)
                if site == "S15" and (
                    digest != record["sha256"]
                    or values[:2] != [int(record["blocks"]), float(record["median_rms"])]
                ):
                    raise ValueError(f"Changed reference at {stamp}")
                yield [stamp, site, *values, digest]


def compare(rows, i, start, end):
    matched = {(t, site): r[i + 1] for t, site, *r in rows if start <= t < end and r[i] >= 1080}
    times = sorted(t for t, s in matched if s == "S15" and all((t, site) in matched for site in SITES))
    y = np.log([[matched[t, site] for site in SITES] for t in times])
    d = np.array([(datetime.fromisoformat(t) - EPOCH).total_seconds() / (86400 * YEAR) for t in times])
    x = np.cos(2 * np.pi * d)
    model = np.column_stack((np.ones(len(d)), d, x, np.sin(2 * np.pi * d)))
    _, res = fit(model, y)
    scores = [corr(x, v) for v in y.T]
    scores += [corr(a, b) for z in (y, res) for a, b in combinations(z.T, 2)]
    return ["raw" if i == 0 else "clean", start, end, len(times), *(round(v, 6) for v in scores)]


if __name__ == "__main__":
    rows = list(results())
    with (HERE / "simultaneous.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["utc", "station", "blocks", "rms", "clean_blocks", "clean_rms", "sha256"])
        out.writerows(rows)
    with (HERE / "sites.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(
            [
                "screen",
                "from",
                "to_exclusive",
                "n",
                "feb14",
                "feb15",
                "feb16",
                "r14_15",
                "r14_16",
                "r15_16",
                "res14_15",
                "res14_16",
                "res15_16",
            ]
        )
        for i in [0, 2]:
            for start, end in [("1972", "1975"), ("1975", "1978"), ("1972", "1978")]:
                out.writerow(compare(rows, i, start, end))
            for year in range(1972, 1978):
                out.writerow(compare(rows, i, str(year), str(year + 1)))
