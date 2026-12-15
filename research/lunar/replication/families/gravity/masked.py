# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Sensitivity to removing all listed glitches, with a filter-width buffer."""

import argparse
import csv
from datetime import datetime

import numpy as np

from align import HERE, RATE, records, save, signal_a7, trace
from classify import N, normalized, seconds, window
from prior.run import equipment_tables, sources
from vertical import STATIONS, stack, vertical


def masks(stations):
    sources(False)
    masks = {s: np.ones(N, bool) for s in stations}
    start = datetime(1977, 5, 27)
    for rows in equipment_tables():
        if next(rows)[0] == "date":
            continue
        for row in rows:
            if row[2][:10] > "1977-05-27" or row[3][:10] < "1977-05-27":
                continue
            a, b = [(datetime.fromisoformat(x)-start).total_seconds() for x in row[2:4]]
            masks[row[6]][max(0, int((a-20)*RATE)):int((b+20)*RATE)+1] = False
    return masks


def measure(station, channel, start, x, refs, mask):
    t = (65567+start)*RATE
    keep = mask[t:t+x.shape[1]]
    def score(data):
        return np.mean([np.sum(normalized(x[:, data])*normalized(r[:, data]), axis=1)
                        for r in refs])
    return (station, channel, start, f"{keep.sum()/RATE:.3f}",
            f"{score(slice(None)):.8f}", f"{score(keep):.8f}")


def run():
    stations = ("12", "14", "15", "16")
    valid = masks(stations)
    signal_a7.trace = trace
    signal_a7.CHANNELS = {s: ("mh1", "mh2") for s in stations}
    matches = (("1975-249-1744", 0), ("1975-304-2056", -81))
    for station in stations:
        current = records("1977-147", (station,))
        training = [(records(key[:8], (station,)), (seconds(key)+lag)*RATE) for key, lag in matches]
        for offset in ((120, 660) if station in ("15", "16") else (120,)):
            q = window(current, 65567*RATE, offset)
            templates = [window(data, t, offset) for data, t in training]
            yield measure(station, "horizontal", offset, q, templates, valid[station])
    signal_a7.trace = vertical
    signal_a7.CHANNELS = {s: ("mhz",) for s in STATIONS}
    with (HERE / "predictions.csv").open() as source:
        tests = {r["event"]: (round(float(r["aligned_s"])*RATE), int(r["sign"]))
                 for r in csv.DictReader(source) if int(r["eligible"])}
    archive = {key: records(key[:8], STATIONS) for key in tests}
    refs = stack(archive, tests)
    for station in STATIONS:
        block = window(records("1977-147", (station,)), 65567*RATE, 120)
        template = np.sum(list(refs[station].values()), axis=0)
        yield measure(station, "vertical", 120, block, [template[None]], valid[station])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("families/gravity/masked.csv", ("station", "motion", "offset_s", "kept_s", "all", "masked"),
         run(), args.check)
