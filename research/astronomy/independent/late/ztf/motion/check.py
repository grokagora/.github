"""Recompute the published motion decisions from the score tables offline."""
import csv
from math import isclose, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def evaluate(sample, count, frames):
    table = read(f"{sample}.csv")
    grid = {(int(r["east"]), int(r["north"])) for r in table}
    expected = {(x, y) for x in range(-50, 51, 10) for y in range(-50, 51, 10)}
    if grid != expected or len(table) != len(expected) or len(frames) != count:
        raise ValueError(f"{sample} sample changed")
    dates = [{int(float(r["mjd_mid"])) for r in frames if r["fold"] == fold} for fold in "01"]
    if dates[0] & dates[1]:
        raise ValueError("A date appears in both halves")
    target, = [r for r in table if r["east"] == r["north"] == "0"]
    controls = [r for r in table if r != target and r["eligible"] == "1"]
    if len(controls) < 110 or target["eligible"] != "1":
        raise ValueError(f"{sample} lacks common controls")
    for row in [target, *controls]:
        score = (float(row["held0"]) + float(row["held1"])) / sqrt(2)
        if not isclose(score, float(row["combined"]), abs_tol=2e-9):
            raise ValueError(f"{sample} inconsistent combined score")
    keys = ("held0", "held1", "combined")
    scores = [float(target[k]) for k in keys]
    rivals = [sum(float(r[k]) >= float(target[k]) for r in controls) for k in keys]
    passed = (min(scores[:2]) >= 3 and max(rivals[:2]) <= 1 and scores[2] >= 5
              and rivals[2] == 0 and float(target["rms"]) <= 1.5)
    boundaries = [sum(any(abs(float(r[k+i])) == 2 for k in "ENuvp") for r in controls) for i in "01"]
    print(sample, scores, rivals, "pass", passed, "boundary controls", boundaries)
    return passed


if __name__ == "__main__":
    rows = read("manifest.csv")
    ids = {r["expid"] for r in rows}
    if len(ids) != 561 or not ids.isdisjoint(r["expid"] for r in read("../forecast.csv")):
        raise ValueError("Duplicate or reused exposure")
    if not evaluate("primary", 286, [r for r in rows if r["year"] < "2024"]):
        raise SystemExit("Primary result changed")
    if evaluate("secondary", 275, [r for r in rows if r["year"] >= "2024"]):
        raise SystemExit("Secondary result changed")
    forward = [r for r in read("forward.csv") if r["path"] == "forward"]
    pooled, = [r for r in forward if r["sample"] == "all"]
    omissions = [r for r in forward if r["sample"].startswith("omit-")]
    if len(omissions) != 165 or float(pooled["score"]) < 5:
        raise SystemExit("Forward sample changed")
    for row in [pooled, *omissions]:
        if (row["controls"], row["rivals"]) != ("120", "0") or float(row["score"]) <= float(row["best_control"]):
            raise SystemExit("Forward ranking changed")
