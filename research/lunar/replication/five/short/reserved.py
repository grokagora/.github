# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Verify the frozen short-period predictions at Apollo 14 and 17."""

import argparse

from search import training
from sp import ROOT, WIDTH, Event, decode, gravity, match, normalized, rows, save


def selected():
    for r in rows(ROOT / "short" / "peaks.csv"):
        if r["test"] == "1":
            yield r["family"], Event(r["group"], r["date"], r["tape"], float(r["anchor_s"]), int(r["sign"]))


def verify(family, e):
    sp, lsg = [], {}
    for label, ref in training():
        if label != family:
            continue
        result = decode(ref, 14)
        if result is not None:
            x, _, i = result
            sp.append(normalized(x[i:i+WIDTH]))
        lsg_record = gravity.decode(ref.tape, int(ref.date[5:]))
        i = round((ref.anchor - lsg_record.start)*gravity.RATE)
        if 0 <= i < len(lsg_record.valid) and lsg_record.valid[i]:
            lsg[ref.date] = ref.sign*normalized(lsg_record.samples[i:i+gravity.WIDTH])
    a = match(decode(e, 14), sp)
    record = gravity.decode(e.tape, int(e.date[5:]))
    b = gravity.test(e.kind, e.date, e.tape, e.anchor, e.sign, record, lsg)[9:14]
    for station, result in ((14, a), (17, b)):
        _, score, count, high, _ = result
        passed = bool(score) and count >= 10000 and float(score) > 0 and (high+1)/(count+1) <= .05/16
        yield (family, e.tape, station, *result, int(passed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    header = ("family", "tape", "station", "lag_s", "correlation", "shifts", "at_least_as_high", "tail", "passes")
    save("five/short/sites.csv", header, (r for f, e in selected() for r in verify(f, e)), args.check)
