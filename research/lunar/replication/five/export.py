# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Export the March A74 comparison for waveform inspection and sonification."""

import argparse
import json

import numpy as np

from acquire_data import HERE
from lsg import training
from stacks import HORIZONTAL, VERTICAL, stacks
from train import RATE, gravity, normalized, records, tape_path, window

DAY = "1976-071"
ANCHOR = 84188.875
FAMILY = "A74"


def station(key, channel, rate, lag, observed, reference):
    x, y = normalized(np.stack([observed, reference]))
    size = int(480*rate)
    if len(x) != size:
        raise ValueError(f"Unexpected sample count for {key}")
    scale = np.sqrt(size)
    return {
        "station": "S"+key, "channel": channel, "rate_hz": rate, "lag_s": lag,
        "correlation": round(float(x @ y), 8),
        "candidate": np.round(x*scale, 5).tolist(), "template": np.round(y*scale, 5).tolist(),
    }


def data():
    result = []
    for group, channels in ((("12", "15", "16"), VERTICAL), (("14",), HORIZONTAL)):
        examples, _ = stacks(group, channels, (120,))
        for key, record in zip(group, records(DAY, group), strict=True):
            block = window([record], round(ANCHOR*RATE), 120)
            ref = examples[FAMILY, key, 120]
            result.append(station(key, channels[0].upper(), RATE, 0, block[0], ref[0]))
    gravity.path = tape_path
    lag, hz = .1875, gravity.RATE
    source = gravity.decode("1.26", 71)
    stack = np.sum(list(training()[FAMILY].values()), axis=0)
    start = round((ANCHOR+lag-source.start)*hz)
    target = source.samples[start:start+600*hz]
    result.append(station("17", "LSG", hz, lag, target[120*hz:], stack[120*hz:]))
    return {"anchor_utc": "1976-03-11T23:23:08.875Z", "window_s": [120, 600],
            "stations": sorted(result, key=lambda x: x["station"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = HERE / "waveforms.json"
    raw = json.dumps(data(), separators=(",", ":"), allow_nan=False)+"\n"
    if args.check:
        if raw != output.read_text():
            raise ValueError("Waveform samples differ")
    else:
        output.write_text(raw)
