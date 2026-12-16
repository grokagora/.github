# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Export the 28 April prediction and comparison patterns for the public player."""

import argparse
import json

import numpy as np

from sp import PACKAGES, RATE, ROOT, WIDTH, decode, gravity, normalized, rows
from export import station
from long import decode_lp, templates
from search import stamp, training
from reserved import selected


def data():
    (family, event), = [(f, e) for f, e in selected() if e.kind == "outside"]
    aligned = stamp(event.date, event.anchor)
    lags = {int(r["station"]): float(r["lag_s"]) for r in rows(ROOT / "short/sites.csv")
            if r["tape"] == event.tape}
    refs = [e for f, e in training() if f == family]
    samples, _, i = decode_lp(event, 12)
    start = i + 120*RATE
    result = [station("12", "MHZ", RATE, 0, samples[2, start:start+WIDTH], templates(family, 12)[120][2])]
    for site in PACKAGES:
        stack = []
        for example in refs:
            trace, _, j = decode(example, site)
            stack.append(normalized(trace[j:j+WIDTH]))
        lag = lags.get(site, 0)
        trace, _, i = decode(event, site)
        start = i + round(lag*RATE)
        result.append(station(str(site), "SHZ", RATE, lag, trace[start:start+WIDTH], np.sum(stack, axis=0)))
    stack = []
    for example in refs:
        rec = gravity.decode(example.tape, int(example.date[5:]))
        j = round((example.anchor-rec.start)*gravity.RATE)
        stack.append(example.sign*normalized(rec.samples[j:j+gravity.WIDTH]))
    rec = gravity.decode(event.tape, int(event.date[5:]))
    start = round((event.anchor+lags[17]-rec.start)*gravity.RATE)
    used = slice(120*gravity.RATE, gravity.WIDTH)
    trace = event.sign*rec.samples[start:start+gravity.WIDTH]
    result.append(station("17", "LSG", gravity.RATE, lags[17], trace[used], np.sum(stack, axis=0)[used]))
    return {"anchor_utc": aligned.isoformat(timespec="milliseconds")+"Z", "window_s": [120, 600], "stations": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = ROOT / "short/waveforms.json"
    raw = json.dumps(data(), separators=(",", ":"), allow_nan=False)+"\n"
    if args.check:
        if raw != output.read_text():
            raise ValueError("Waveform samples differ")
    else:
        output.write_text(raw)
