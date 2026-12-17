# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5"]
# ///
"""Audit mode bits on the local tape sample and compare the two October payloads."""

import argparse
import csv
from collections import Counter
from datetime import datetime, timedelta

import numpy as np

from readings import HERE
from readings import shield_raw as pse

SITE = {18: 12, 22: 14, 19: 15, 17: 16}
OCTOBER = {14: ("p14s/pse.a14.2.86", "2a3fc98d9feb183fb50c723a959fa2c0"),
           15: ("p15s/pse.a15.1.90", "edb8b08e26c6669a2f85086258860c30")}


def read(row):
    records = np.fromfile(pse.fetch(row), dtype=">u2").reshape(-1, 9728)
    if not (records[:, 1] == int(row["site"])).all() or np.ptp(records[:, 5]):
        raise ValueError(f"Inconsistent header in {row['file']}")
    width = 18 if records[0, 5] else 36
    a = records[:, 8:].reshape(-1, width)
    physical = (records.shape[1] - 8) // (90 * width)
    flags = np.repeat((records[:, 7, None] >> np.arange(physical)) & 1, 90)
    valid = (a[:, 4] == 0xe241) & (a[:, 5] >> 8 == 0xd9) & (a[:, 2] & 254 == 2)
    valid &= (a[:, 0] < 32768) & (flags == 0)
    return a, valid, (a[:, 5] >> 1) & 127


def scan():
    with (HERE / "stations.csv").open() as fp:
        sources = list(csv.DictReader(fp))
    with (HERE / "identities.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["file", "expected", "checked", "disagree", "successive_disagreements"])
        for src in sources:
            a, valid, frame = read(src)
            candidates = np.flatnonzero(frame[:-4] == 1)
            slots = candidates[:, None] + np.arange(5)
            good = (valid[slots] & (frame[slots] == np.arange(1, 6))).all(axis=1)
            keys = (a[slots[good], 5] & 1) @ np.array([16, 8, 4, 2, 1])
            wrong = np.array([SITE.get(k) != int(src["site"]) for k in keys], dtype=bool)
            pairs = (np.diff(candidates[good][wrong]) == 90) & (np.diff(keys[wrong]) == 0)
            out.writerow([src["file"], src["site"], len(keys), wrong.sum(), pairs.sum()])


def october(site):
    name, md5 = OCTOBER[site]
    a, valid, frame = read({"site": site, "file": name, "md5": md5})
    ms = a[:, 0].astype("int64") * 1048576 + a[:, 1].astype("int64")*16 + (a[:, 2] >> 12)
    start = datetime(1971, 10, 29, 16, 2)
    offset = (start-datetime(1970, 12, 31)) // timedelta(milliseconds=1)
    for i in np.flatnonzero(valid & (ms >= offset) & (ms < offset+600000)):
        yield start + timedelta(milliseconds=int(ms[i])-offset), int(frame[i]), a[i, 4:].tobytes()


def compare():
    reference = list(october(14))
    results = []
    for t, f, payload in october(15):
        u, g, other = min(reference, key=lambda a: abs(a[0]-t))
        if f != g or abs(t-u) > timedelta(milliseconds=15):
            continue
        x, y = (int.from_bytes(p, "big") for p in (payload, other))
        # Word 24 occupies bits 11..20 of the sixth packed 32-bit word.
        shift = 32*10 + 11
        differences = ((x ^ y) & ~(1023 << shift)).bit_count()
        results.append([t.isoformat(timespec="milliseconds"), (t-u).total_seconds()*1000,
                        f, payload[3] & 1, int.from_bytes(payload[32:34], "big") >> 6,
                        x >> shift & 1023, y >> shift & 1023, differences])
    with (HERE / "overlap.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["utc15", "delta_ms", "frame", "mode", "hk15", "word24_15", "word24_14", "other_bit_changes"])
        out.writerows(results)
    print(len(results), "aligned frames", Counter(r[1] for r in results), "other changed bits", sum(r[-1] for r in results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="also read the 87-file sample")
    if parser.parse_args().all:
        scan()
    compare()
