"""Remove the minutes near cataloged arrivals while keeping the observed hours."""

from datetime import datetime

import numpy as np
from clock_io import rows, save
from ground_archive import directory, filenames
from ground_compare import compare
from ground_waves import DT, N, measure, paired, stacks, summarize
from thermal_sources import HOUR, catalog


def trim(data, times, lookup, hashes, minutes):
    pairs = []
    retained = []
    lost = 0
    seconds = N * DT
    starts = np.concatenate([offset + 2.4 + seconds * np.arange(88) for offset in (-1800, 0)])
    for r in data:
        t = datetime.fromisoformat(r["center"])
        x, run = paired(list(filenames(r["center"])), lookup, hashes)
        keep = run * DT < 2
        if keep.sum() != int(r["segments"]):
            raise ValueError(r["center"])
        for event in times:
            if abs(event - t) > HOUR:
                continue
            delta = (event - t).total_seconds()
            keep &= (starts + seconds <= delta - 60 * minutes) | (starts >= delta + 60 * minutes)
        lost += int(r["segments"]) - keep.sum()
        if keep.sum() * seconds < 1800:
            continue
        aligned, shifted, m = measure(x[:, keep])
        pairs.append((r["midnight"], aligned, shifted))
        retained.append(dict(r, ratio=m[2], arrival=m[3], near=m[4], far=m[5], shift=m[6]))
    nights, stats = compare(retained)
    chosen = {r["center"] for r in retained}
    _, baseline = compare([r for r in data if r["center"] in chosen])
    waves = {key: values for key, region, *values in summarize(stacks(pairs)) if region == "arrival"}
    return [
        minutes,
        len(retained),
        len(nights),
        lost,
        waves["all"][-2],
        waves["all"][1],
        waves["all_shift"][1],
        baseline[0][2],
        *stats[0][1:],
    ]


if __name__ == "__main__":
    lookup = directory()
    hashes = {r["file"]: r["sha256"] for r in rows("ground_archive.csv")}
    data = [r for r in rows("ground_hours.csv") if r["arrival"]]
    times = [t for group in catalog().values() for t in group]
    values = [trim(data, times, lookup, hashes, n) for n in (1, 2, 5)]
    save(
        "thermal_source_trim.csv",
        "minutes hours nights segments_removed lag rms rms_shift untrimmed_ratio arrival ratio near far shift",
        values,
    )
