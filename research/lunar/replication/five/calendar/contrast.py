# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Measure both windows of each fixed within-day test from the same raw traces."""

import csv
import hashlib
import io
import runpy
import sys
from itertools import batched
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MODEL = runpy.run_path(str(HERE / "spectra.py"))
DIGEST = "caeaa4f5e307316d695256a51a74832833584d373ca56852c26b9818e27fc4cb"


def evaluate(a, b):
    day = a["day"]
    if day != b["day"]:
        raise ValueError(day)
    shz, hx = MODEL["record"](day, "shz")
    att, ha = MODEL["record"](day, "att")
    power, ok = MODEL["levels"](day, shz, att)
    for window in (a, b):
        i, j = [int(window[k]) // 10 for k in ("begin_s", "end_s")]
        n, m = ok.sum(), ok[i:j].sum()
        if 2*n < len(ok) or 2*m < j-i:
            yield window["window_id"], day, hx, ha, n, m, "", "", "gaps"
            continue
        peaks = 10*np.log10(np.nanmax(power[i:j], axis=0)/np.nanmedian(power, axis=0))
        yield window["window_id"], day, hx, ha, n, m, *(f"{v:.6f}" for v in peaks), "ok"


def main():
    data = (HERE / "paired.csv").read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Selected pairs have changed")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("window_id", *MODEL["HEADER"]))
    for a, b in batched(csv.DictReader(io.StringIO(data.decode("ascii"))), 2):
        writer.writerows(evaluate(a, b))
        sys.stdout.flush()


if __name__ == "__main__":
    main()
