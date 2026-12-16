# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Measure both readings of two conflicting S15 rows in the May pilot."""

import csv
import runpy
import sys
from pathlib import Path

import numpy as np

MODEL = runpy.run_path(str(Path(__file__).with_name("spectra.py")))
HEADER = ("day", "shz_sha256", "att_sha256", "window", "frames", "peak_mid_s", "db4", "db8")


def compare(record=MODEL["record"]):
    for day in ("1977-146", "1977-148", "1977-151"):
        shz, hx = record(day, "shz")
        att, ha = record(day, "att")
        power, ok = MODEL["levels"](day, shz, att)
        median = np.nanmedian(power, axis=0)
        for key, lo, hi in (("9453", 357, 378), ("9467", 382, 427)):
            a, b = 6*lo, 6*hi
            db = 10*np.log10(power[a:b]/median)
            k = np.nanargmax(db.mean(axis=1))
            yield day, hx, ha, key, ok[a:b].sum(), (a+k)*10+5, *(f"{v:.4f}" for v in db[k])


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(compare())
