"""Recompute the one-bit alarms directly from saved half-hours and frozen rules.

The sample alignment, half-hour measurements, training and horizon calculations
are shared inputs. The scan itself uses no absolute time or sunrise information.
"""

import argparse
import csv
import gzip
import json
import math
from datetime import datetime, timedelta
from pathlib import Path

START = datetime(1975, 7, 1)
END = datetime(1977, 10, 1)
STEP = timedelta(minutes=30)
STATIONS = ("14", "15", "16")


def signals(root, rules):
    slots = {
        (START + i * STEP).isoformat(timespec="minutes"): i for i in range((END - START) // STEP)
    }
    unseen = object()
    data = {s: [unseen] * len(slots) for s in STATIONS}
    with gzip.open(root / "halfhours.csv.gz", "rt") as fp:
        for row in csv.DictReader(fp):
            stamp, s = row["utc"], row["station"]
            if stamp < "1975-07-01":
                continue
            if stamp not in slots or s not in data or data[s][slots[stamp]] is not unseen:
                raise ValueError(f"Unexpected or duplicate half-hour {s} {stamp}")
            rule = rules[s]["bit"]
            raw = row[rule["feature"]]
            value = float(raw) if raw else math.nan
            ok = int(row["blocks"]) >= 90 and math.isfinite(value)
            data[s][slots[stamp]] = int(value > rule["transform"]["cut"]) if ok else None
    if any(unseen in series for series in data.values()):
        raise ValueError("Missing test half-hour")
    return data


def pick(bits, rule):
    radius = rule["width"]
    weight, mean = rule["weight"], rule["mean"]
    if len(weight) != 2 * radius or len(mean) != len(weight):
        raise ValueError("Unexpected template size")
    required = 0.75 * math.fsum(weight)
    padded = [None] * radius + bits + [None] * radius
    scores = []
    for i in range(len(bits)):
        # Boundary i separates the previous half-hour from the one starting at i.
        use = [j for j in range(len(weight)) if padded[i + j] is not None]
        if 5 * len(use) < 4 * len(weight):
            continue
        mass = math.fsum(weight[j] for j in use)
        if mass <= 0 or mass < required:
            continue
        loss = math.fsum(weight[j] * (padded[i + j] - mean[j]) ** 2 for j in use)
        scores.append((round(-loss / mass, 10), i))
    selected = []
    for score, index in sorted(scores, key=lambda x: (-x[0], x[1])):
        if all(abs(index - other) >= 144 for _, other in selected):
            selected.append((score, index))
            if len(selected) == 28:
                return selected
    raise ValueError("Fewer than 28 alarms")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).parent)
    root = parser.parse_args().root
    rules = json.loads((root / "dawn_rules.json").read_text())
    alarms = {s: pick(data, rules[s]["bit"]) for s, data in signals(root, rules).items()}

    truth = {s: [] for s in STATIONS}
    with (root / "geometry/horizon.csv").open() as fp:
        for row in csv.DictReader(fp):
            t = datetime.fromisoformat(row["utc"].removesuffix("Z"))
            if row["event"] == "sunrise" and START <= t < END:
                truth[row["station"].removeprefix("S")].append(t)
    saved = {}
    with (root / "dawn_alarms.csv").open() as fp:
        for row in csv.DictReader(fp):
            if row["reader"] != "bit":
                continue
            key = row["station"], int(row["rank"])
            if key in saved:
                raise ValueError(f"Duplicate alarm {key}")
            saved[key] = row
    if len(saved) != 84:
        raise ValueError("Expected 84 one-bit alarms")
    for s, picks in alarms.items():
        times = [START + i * STEP for _, i in picks]
        for rank, (score, _) in enumerate(picks, 1):
            t = times[rank - 1]
            sunrise = min(truth[s], key=lambda z: (abs(t - z), z))
            row = saved[s, rank]
            error = (t - sunrise).total_seconds()
            if (
                t.isoformat() != row["utc"]
                or sunrise.isoformat() != row["nearest_utc"]
                or error != float(row["error_s"])
                or not math.isclose(score, float(row["score"]), rel_tol=0, abs_tol=1e-8)
            ):
                raise ValueError(
                    f"Mismatch at S{s} alarm {rank}, expected {t}, {score}, {sunrise}, {error}"
                )
        distances = [min(abs(t - z) for t in times) for z in truth[s]]
        hits = [sum(d <= timedelta(minutes=m) for d in distances) for m in (60, 180)]
        print(
            f"S{s} matched 28 alarms. {hits[0]} of {len(distances)} sunrises within 60 min, "
            f"{hits[1]} within 180 min."
        )


if __name__ == "__main__":
    main()
