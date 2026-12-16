# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Apply fixed predictions to raw S17 work tapes."""

import argparse

from acquire_data import HERE
from stacks import FAMILIES
from train import gravity, rows, save, tape_path

HEADER = ("family", *gravity.HEADER[:-1], "meets_rank")


def training():
    refs = rows(HERE / "offsets.csv")
    templates = {}
    for family in FAMILIES:
        entries = {row["event"]: row for row in refs if row["family"] == family}
        tapes = {k: gravity.decode(r["tape"], int(k[5:8])) for k, r in entries.items()}
        templates[family] = gravity.templates(entries, tapes)
    return templates


def observations():
    gravity.path = tape_path
    templates = training()
    for r in rows(HERE / "tapes.csv"):
        family, day, tape = r["family"], r["day"], r["tape"]
        kind, anchor, sign = r["pool"], float(r["anchor_s"]), int(r["sign"])
        refs = templates[family]
        if not tape:
            yield family, kind, day, tape, f"{anchor:.3f}", sign, len(refs), *([""]*8), 0
            continue
        rec = gravity.decode(tape, int(day[5:8]))
        result = gravity.test(kind, day, tape, anchor, sign, rec, refs)
        *values, shifts, high, tail, _ = result
        passed = False
        if tail:
            corr = float(values[-1]) * sign
            cutoff = .01 if kind == "control" else .05/32
            passed = shifts >= 10000 and corr > 0 and (high+1)/(shifts+1) <= cutoff
        yield family, *values, shifts, high, tail, int(passed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("five/lsg.csv", HEADER, observations(), args.check)
