"""Supply the independent work tapes after the target list is locked."""

import argparse
import csv

from acquire_data import CACHE, HERE, sources, verify


def files():
    with (HERE / "tapes.csv").open() as source:
        tapes = dict((r["tape"], r["md5"]) for r in csv.DictReader(source) if r["tape"])
    sources.CACHE = CACHE
    for tape, digest in tapes.items():
        yield sources.wtn(tape, digest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    verify("lsg", files(), args.collect)
