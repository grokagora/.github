"""Export the September 1974 A6 station comparisons for the waveform player."""

import argparse
import json

import numpy as np

import validate_short as short
from review import station_day
from scan_gap import HERE, RATE, records, signal_a7, stacks
from export import station
from stacks import VERTICAL
from train import rows, window

DAY = "1974-250"
ANCHOR = "63342.250"


def target(name):
    return [r for r in rows(HERE / f"{name}.csv") if (r["day"], r["anchor_s"]) == (DAY, ANCHOR)]


def data():
    prediction, = target("challenge")
    decision, = target("decisions")
    family, sign = prediction["family"], int(prediction["sign"])
    templates, _ = stacks(("12",), VERTICAL, (120,))
    signal_a7.trace = station_day(DAY)
    samples = window(records(DAY, ("12",)), round(float(ANCHOR)*RATE), 120)
    result = [station("12", "MHZ", RATE, 0, sign*samples[0], templates[family, "12", 120][0])]

    lags = {r["station"]: float(r["lag_s"]) for r in target("short")}
    clips = short.library()
    for site, index, wave in short.signals(prediction, "short"):
        refs = [x for (s, f, _), x in clips.items() if s == site and f == family]
        start = index + round(lags[site]*short.RATE)
        samples = wave[0][start:start+short.WIDTH]
        result.append(station(site, "SHZ", short.RATE, lags[site], sign*samples, np.sum(refs, axis=0)))
    return {"anchor_utc": decision["utc"], "window_s": [120, 600], "stations": result}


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
