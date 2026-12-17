"""Compare three dawn delay predictions without using later peaks for calibration."""

import argparse
import csv
import math
from collections import defaultdict
from datetime import datetime, timedelta
from statistics import mean, median

from continuous_bins import METHODS
from continuous_fetch import BEGIN, HERE
from dawn import SPLIT, rows
from rank import save

HEADER = (
    "station",
    "dawn",
    "split",
    "valid",
    "peak",
    "lag_s",
    "slope_deg_h",
    "light_s",
    "delay_error_s",
    "angle_error_s",
    "terrain_error_s",
)


def read(path):
    with (HERE / "geometry" / path).open() as fp:
        return list(csv.DictReader(fp))


def measure(early):
    signal = defaultdict(dict)
    for row in rows(early):
        if int(row[2]) >= 90 and row[3 + METHODS.index("energy")]:
            signal["S" + row[1]][row[0]] = float(row[3 + METHODS.index("energy")])
    delays = {(r["station"], r["radial_utc"]): int(r["delay_s"]) for r in read("terrain.csv")}
    for row in read("horizon.csv"):
        site = row["station"]
        dawn = datetime.fromisoformat(row["utc"][:-1])
        if row["event"] != "sunrise" or (dawn < SPLIT) != early:
            continue
        lead = int((dawn - BEGIN).total_seconds() - 900)
        t = BEGIN + timedelta(minutes=30 * math.ceil(lead / 1800))
        candidates = []
        for j in range(48):
            start = t + timedelta(minutes=j * 30)
            value = signal[site].get(start.isoformat(timespec="minutes"))
            if value is not None:
                candidates.append((start + timedelta(minutes=15), value))
        lag = peak = ""
        if len(candidates) >= 36:
            selected = max(candidates, key=lambda x: x[1])[0]
            lag = int((selected - dawn).total_seconds())
            peak = selected.isoformat()
        yield (
            site,
            dawn.isoformat(),
            "train" if early else "test",
            len(candidates),
            peak,
            lag,
            float(row["slope_deg_h"]),
            delays[site, row["utc"]],
        )


def fit(records):
    params = {}
    for station in ("S14", "S15", "S16"):
        values = [
            (lag, slope, light)
            for site, _, _, _, peak, lag, slope, light in records
            if site == station and peak
        ]
        params[station] = (
            median(t for t, _, _ in values),
            median(t * s for t, s, _ in values),
            median(t - l for t, _, l in values),
        )
    return params


def compare(records, params):
    for row in records:
        site, _, _, _, peak, dt, rise, light = row
        if not peak:
            yield *row, "", "", ""
            continue
        a, b, c = params[site]
        yield *row, *(f"{dt - y:.3f}" for y in (a, b / rise, light + c))


def report(results, split):
    for station in ("S14", "S15", "S16", "all"):
        records = [r for r in results if r[2] == split and (station == "all" or r[0] == station)]
        good = [r for r in records if r[4]]
        summary = []
        for j in range(3):
            errors = [abs(float(r[8 + j])) / 60 for r in good]
            summary.append((round(mean(min(e, 180) for e in errors), 2), round(mean(errors), 2)))
        print(split, station, len(good), len(records), "capped/raw minutes", *summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--early", action="store_true")
    args = parser.parse_args()
    train = list(measure(True))
    params = fit(train)
    print(params)
    scores = list(compare(train, params))
    report(scores, "train")
    if not args.early:
        scores.extend(compare(measure(False), params))
        report(scores, "test")
        save("skyline", HEADER, scores, args.check)
