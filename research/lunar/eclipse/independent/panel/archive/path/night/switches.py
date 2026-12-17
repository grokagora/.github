"""Compare the periods inside and outside opposite calibration steps."""

import csv
import hashlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

import numpy as np
from obspy import Stream, UTCDateTime, read

from injection import HERE, fetch
from raw import fluctuations


def blocks(stream, start, end):
    part = stream.slice(UTCDateTime(start), UTCDateTime(end), nearest_sample=False)
    _, rms, clean = fluctuations(part, "S15")
    return rms, clean


def compare(pre, middle, post, sign):
    sizes = [len(pre), len(middle), len(post)]
    if min(len(pre), len(post)) < 12 or len(middle) < 3:
        return [*sizes, "", "", ""]
    outer = np.median(pre + post)
    inside = np.median(middle)
    return [*sizes, round(inside, 8), round(outer, 8), round((inside / outer) ** sign, 8)]


def score(r):
    a, b = [datetime.fromisoformat(r[k]) for k in ("first", "second")]
    sign = 1 if float(r["peak1"]) > 0 else -1
    margin = timedelta(seconds=250)
    gap = timedelta(seconds=10)
    path = fetch(a - margin, b + margin)
    stream = read(str(path), format="MSEED") if path.stat().st_size else Stream()
    t = a + timedelta(seconds=float(r["delay1"]))
    u = b + timedelta(seconds=float(r["delay2"]))
    before = blocks(stream, t - margin, t - gap)
    during = blocks(stream, t + gap, u - gap)
    after = blocks(stream, u + gap, u + margin)
    values = [v for periods in zip(before, during, after) for v in compare(*periods, sign)]
    return [
        r["utc"],
        r["first"],
        "on" if sign > 0 else "off",
        *values,
        hashlib.sha256(path.read_bytes()).hexdigest(),
    ]


def report(rows):
    with (HERE / "pulses.csv").open() as fp:
        original = {r["utc"] for r in csv.DictReader(fp)}
    for k in (8, 14):
        for label in ("all", "on", "off", "other"):
            values = [
                r[k]
                for r in rows
                if r[k] and (label in ("all", r[2]) or (label == "other" and r[0] not in original))
            ]
            print(k, label, len(values), sum(x > 1 for x in values), round(float(np.median(values)), 4))


if __name__ == "__main__":
    with (HERE / "extended.csv").open() as fp:
        targets = [
            r
            for r in csv.DictReader(fp)
            if r["status"] == "ok" and abs(float(r["peak1"]) + float(r["peak2"])) <= 10
        ]
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(score, targets))
    with (HERE / "switches.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        fields = ["pre", "inside", "post", "rms_in", "rms_out", "on_off"]
        out.writerow(["utc", "first", "between", *fields, *["clean_" + k for k in fields], "sha256"])
        out.writerows(rows)
    report(rows)
