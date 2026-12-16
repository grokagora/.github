# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Compare individual records, excluding every example used to train the four stacks."""

import argparse
from itertools import groupby

import numpy as np

from acquire_data import HERE
from stacks import HORIZONTAL, configure
from train import RATE, STATIONS, classify, correlate, normalized, records, rows, save, seconds, window
from specificity.run import library


def segments(day, t, lag):
    data = records(day)
    slices = [window(data, t, start, lag) for start in (120, 660)]
    if any(x is None for x in slices):
        return None
    return np.vstack(slices)


def compare(query, reference):
    results = [correlate(a, b) for a, b in zip(query, reference, strict=True)]
    early, late = np.array(results).reshape(2, 4, -1).mean(axis=1)
    mean = (early+late)/2
    k = int(np.argmax(abs(mean)))
    sign = int(np.sign(mean[k]))
    return (f"{k/RATE - 180:.3f}", sign, f"{sign*early[k]:.8f}", f"{sign*late[k]:.8f}",
            f"{abs(mean[k]):.8f}")


def comparisons():
    configure(STATIONS, HORIZONTAL)
    tests = []
    for r in rows(HERE / "tapes.csv"):
        key = (r["day"], r["anchor_s"], r["family"])
        q = segments(r["day"], round(float(r["anchor_s"])*RATE), 0)
        if q is None:
            raise ValueError(f"No query: {key}")
        tests.append((key, normalized(q)))
    exclude = {r["event"] for r in rows(HERE / "offsets.csv")}
    examples = sorted((k, f) for k, f in set(library()) | set(classify.VALIDATION.items()) if k not in exclude)
    for day, entries in groupby(examples, key=lambda x: x[0][:8]):
        data = records(day)
        for event, family in entries:
            blocks = [window(data, seconds(event)*RATE, start, 180*RATE) for start in (120, 660)]
            ref = None if any(x is None for x in blocks) else np.vstack(blocks)
            for key, query in tests:
                result = ("",)*5 if ref is None else compare(query, ref)
                yield (*key, event, family, *result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    header = ("day", "anchor_s", "family", "event", "source", "lag_s", "sign", "early", "late", "mean")
    save("five/rivals.csv", header, comparisons(), args.check)
