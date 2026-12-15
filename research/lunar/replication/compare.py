# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Measure the second pair of stations for above-threshold catalog controls."""

import argparse
import csv

from run import CHECKS, PICKS, ROOT, replicate, save, templates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stack, _ = templates()
    for label, name in (("controls", "comparison"), ("search", "coincidences")):
        with (ROOT / f"{label}_catalog.csv").open() as source:
            rows = [r for r in list(csv.reader(source))[1:] if int(r[-1])]
        scores = replicate([r[2:] for r in rows], stack)
        output = [(*r[:2], *s) for r, s in zip(rows, scores, strict=True)]
        save(f"{name}.csv", ("event", "label", *PICKS, *CHECKS), output, args.check)


if __name__ == "__main__":
    main()
