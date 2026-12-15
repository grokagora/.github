"""Recompute the paired-image decision from published scores without FITS files."""

import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / f"{name}.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


def require(test, label):
    if not test:
        raise ValueError(f"Paired-image check failed at {label}")


def decision(rows):
    target, = [r for r in rows if r["east"] == r["north"] == "0"]
    controls = [r for r in rows if r != target and r.get("eligible", r.get("valid")) == "1"]
    require(len(controls) == 80, "control coverage")
    for key in ("nominal", "peak"):
        require(float(target[key]) > max(float(r[key]) for r in controls), key)
    require(float(target["nominal"]) >= 3, "nominal cutoff")
    require(math.hypot(float(target["a"])-1, float(target["b"])) <= 0.20, "multiplier")
    return target, controls


def check():
    pairs = read("pairs")
    require(len(pairs) == 22 and len({r[k] for r in pairs for k in ("first", "last")}) == 44, "pairs")
    total = sum(float(r["weight"]) for r in pairs)
    annual = defaultdict(float)
    for r in pairs:
        annual[r["year"]] += float(r["weight"])*float(r["contrast"])
    require(sum(s > 0 for s in annual.values()) >= 2, "annual signs")
    target, controls = decision(read("tracks"))
    raw = sum(annual.values()) / math.sqrt(2*total)
    base = median(float(r["raw"]) for r in controls)
    scale = 1.4826 * median(abs(float(r["raw"])-base) for r in controls)
    require(abs((raw-base)/scale - float(target["nominal"])) < 1e-7, "exchange")
    grid = {(float(r["a"]),float(r["b"])):float(r["raw"]) for r in read("target")}
    require(max(grid, key=grid.get) == (1, -0.05), "maximum")
    require(all(abs(v+grid[-a,-b]) < 1e-7 for (a,b), v in grid.items()), "reversal")
    dates = read("dates")
    require(len(dates) == 32 and sum(int(r["peak_rivals"]) == 0 for r in dates) == 31, "dates")
    require([int(r["rivals"]) for r in read("transfer")] == [0,11,0], "transfer")
    calibrated, trials = decision(read("calibrated"))
    require(sum(float(r["raw"]) > 0 for r in read("annual") if r["year"] != "all") >= 2, "calibration")
    for r in trials:
        require(max(abs(float(r[k])-float(r["nominal"])) for k in ("static_a","static_b")) < 0.03,
                "static injection")
        require(float(r["moving"])-float(r["nominal"]) > 5.9, "moving injection")
    print(f"Palomar, 22 pairs and 80 controls, peak scores {float(target['peak']):.2f} and {float(calibrated['peak']):.2f}")


if __name__ == "__main__":
    check()
