# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Use only the two new A74 candidates to predict separate gravimeter recordings."""

import argparse

import numpy as np

from acquire_data import CACHE, HERE, acquire, sources, verify
from lsg import training
from screen import STATIONS, WINDOWS
from stacks import HORIZONTAL, stacks
from train import RATE, gravity, normalized, records, rows, save, seconds, tape_path
from flanks.run import station_curve

TAPES = {
    "1976-077-0123": ("1.37", "f9b174f2e970eddf5ff70a6245d3ffc5"),
    "1976-100-1425": ("2.28", "dfd276541a9c907eef3af63aad3462fb"),
    "1976-104-1202": ("2.37", "ef83af0fd83bb6077292352dfae456b6"),
    "1976-129-0433": ("3.20", "979c405c0c136c4bb735cca07900e50a"),
}


def forecasts():
    templates, _ = stacks(STATIONS, HORIZONTAL, WINDOWS)
    for event, (tape, _) in TAPES.items():
        data = records(event[:8])
        x = [station_curve(record, templates["A74", station, start], start)
             for start in WINDOWS for station, record in zip(STATIONS, data, strict=True)]
        total = sum(x)/2
        value = seconds(event)*RATE
        samples = np.arange(value - 180*RATE, value + 180*RATE + 1)
        valid = samples[np.isfinite(total[samples])]
        if not len(valid):
            yield event, tape, "", "", "", "", "", "", "", 0
            continue
        i = valid[np.argmax(abs(total[valid]))]
        sign = int(np.sign(total[i]))
        a, b, c, d = (sign*y[i] for y in x)
        ok = abs(total[i]) >= 7 and min(a+b, c+d, a+c, b+d) >= 2
        yield (event, tape, f"{i/RATE:.3f}", sign, *(f"{y:.6f}" for y in (a,b,c,d,abs(total[i]))), int(ok))


def archive(day, tape, anchor):
    t = float(anchor)
    rec = gravity.decode(tape, int(day[5:8]))
    i = round((t-rec.start)*gravity.RATE)
    if not rec.valid[i]:
        raise ValueError(f"Unusable candidate at {day}")
    return normalized(rec.samples[i:i+gravity.WIDTH])


def challenge():
    gravity.path = tape_path
    original = training()["A74"]
    new = {"1976-071": archive("1976-071", "1.26", 84188.875+.1875),
           "1977-148": archive("1977-148", "16.22", 21974.25+.125)}
    for row in rows(HERE / "forecasts.csv"):
        key, tape = row["event"], row["tape"]
        if not row["aligned_s"]:
            for name in ("candidates", "original"):
                yield name, key, *([""]*8), 0
            continue
        record = gravity.decode(tape, int(key[5:8]))
        anchor, sign = float(row["aligned_s"]), int(row["sign"])
        for name, refs in (("candidates", new), ("original", original)):
            score = gravity.test("known", key, tape, anchor, sign, record, refs)
            lag, correlation, n, high, tail, _ = score[-6:]
            parts = ["", ""]
            passed = False
            if tail:
                passed = (row["eligible"] == "1" and n >= 10000 and (high+1)/(n+1) <= .05/4
                          and sign*float(correlation) > 0)
                if name == "candidates":
                    i = round((anchor+float(lag)-record.start)*gravity.RATE)
                    q = sign*normalized(record.samples[i:i+gravity.WIDTH])
                    parts = [f"{v @ q:.8f}" for v in refs.values()]
                    passed = passed and min(map(float, parts)) > 0
            yield name, key, score[6], lag, correlation, *parts, n, high, tail, int(passed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("forecast", "challenge"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.stage == "forecast":
        verify("prediction_pse", (acquire.fetch("screen", k[:8]) for k in TAPES), not args.check)
        header = ("event", "tape", "aligned_s", "sign", "early_15", "early_16", "late_15", "late_16",
                  "score", "eligible")
        save("five/forecasts.csv", header, forecasts(), args.check)
    else:
        sources.CACHE = CACHE
        verify("prediction_lsg", (sources.wtn(*v) for v in TAPES.values()), not args.check)
        header = ("templates", "event", "synthetic_times", "lag_s", "correlation", "march", "may",
                  "shifts", "at_least_as_high", "tail", "passes")
        save("five/challenge.csv", header, challenge(), args.check)
