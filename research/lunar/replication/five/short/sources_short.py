# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Compare the new time with the earlier library, omitting all training events."""

import argparse
from itertools import groupby

from sp import ROOT, normalized, rows, save
from reserved import selected
from search import stamp
from rivals import STATIONS, HORIZONTAL, RATE, classify, compare, configure, library, seconds, segments


def source_check():
    configure(STATIONS, HORIZONTAL)
    e, = [e for _, e in selected() if e.kind == "outside"]
    when = stamp(e.date, e.anchor)
    query = normalized(segments(when.strftime("%Y-%j"), round((e.anchor % 86400)*RATE), 0))
    skip = {r["event"] for r in rows(ROOT / "offsets.csv")}
    examples = set(library()) | set(classify.VALIDATION.items())
    examples = sorted((k, f) for k, f in examples if k not in skip and k[:8] >= "1974-258")
    for day, entries in groupby(examples, key=lambda x: x[0][:8]):
        for key, family in entries:
            ref = segments(day, seconds(key)*RATE, 180*RATE)
            result = ("",)*5 if ref is None else compare(query, ref)
            yield (key, family, *result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("five/short/rivals.csv", ("event", "source", "lag_s", "sign", "early", "late", "mean"),
         source_check(), args.check)
