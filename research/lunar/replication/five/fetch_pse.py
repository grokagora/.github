"""Download the two-station date list and, separately, independent stations."""

import argparse
import csv

from acquire_data import HERE, acquire, verify


def dates(stage):
    if stage == "screen":
        return (HERE / "dates.txt").read_text().splitlines()
    with (HERE / "selected.csv").open() as source:
        return sorted({row["day"] for row in csv.DictReader(source)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "followup"))
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    files = (acquire.fetch(args.stage, day) for day in dates(args.stage))
    verify(args.stage, files, args.collect)
