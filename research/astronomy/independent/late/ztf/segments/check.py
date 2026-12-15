"""Audit the fixed split, nominal scores, control ranks and paired decisions offline."""

from collections import defaultdict
import csv
import gzip
from itertools import combinations
from math import hypot, isclose, sqrt
from pathlib import Path
import runpy
from statistics import median

HERE = Path(__file__).resolve().parent
SPLIT = runpy.run_path(str(HERE / "split.py"))


def read(name):
    with (HERE / name).open() as stream:
        return list(csv.DictReader(stream))


def close(a, b):
    if not isclose(float(a), float(b), abs_tol=1e-6):
        raise ValueError(f"{a} differs from {b}")


def scores(images):
    groups = {r["expid"]: r for r in images}
    data = defaultdict(list)
    with gzip.open(HERE.parent / "contributions.csv.gz", "rt") as stream:
        for r in csv.DictReader(stream):
            if r["expid"] in groups and r["center"]:
                exposure = groups[r["expid"]]
                close(r["weight"], exposure["weight"])
                key = exposure["group"], r["east"], r["north"]
                data[key].append((float(r["weight"]), float(r["center"])))
    return {k: sum(w*x for w, x in pairs) / sqrt(sum(w*w for w, _ in pairs))
            for k, pairs in data.items()}


def validate(group, tracks, nominal):
    grid = [r for r in tracks if r["group"] == group["group"]]
    rows = [r for r in grid if r["peak"]]
    if group["outcome"] == "inconclusive":
        assert int(group["controls"]) < 100 or not rows
        return
    steps = range(-50, 51, 10)
    assert len(grid) == 121
    assert {(int(r["east"]), int(r["north"])) for r in grid} == {(x, y) for x in steps for y in steps}
    target, = [r for r in rows if r["east"] == r["north"] == "0"]
    controls = [r for r in rows if r is not target]
    assert len(controls) == int(group["controls"]) >= 100
    for r in rows:
        center = nominal[r["group"], r["east"], r["north"]]
        close((center - float(group["median"])) / float(group["scatter"]), r["center"])
        assert int(r["valid"]) >= 102 and hypot(float(r["dx"]), float(r["dy"])) <= 1.5
        assert float(r["peak"]) >= float(r["center"])
    centers = [float(r["center"]) for r in controls]
    close(median(centers), 0)
    close(1.4826 * median([abs(s) for s in centers]), 1)
    for k in ("center", "dx", "dy", "peak"):
        close(group[k], target[k])
    for k in ("center", "peak"):
        assert int(group[k + "_ge"]) == sum(float(c[k]) >= float(target[k]) for c in controls)
    positive = (int(group["center_ge"]) <= 0.05 * len(controls)
                and float(target["peak"]) >= 5 / sqrt(2) and int(group["peak_ge"]) == 0)
    assert positive == (group["outcome"] == "positive")


def position(rows):
    norm = sum(map(SPLIT["weight"], rows))
    return {key: sum(float(r[key]) * SPLIT["weight"](r) for r in rows) / norm
            for key in ("mjd_mid", "ra", "dec")}


def main():
    if SPLIT["save"]() != (HERE / "groups.csv").read_text():
        raise ValueError("Membership changed")
    rows, omit = SPLIT["split"]()
    images = [r for r in rows if SPLIT["night"](r) not in omit]
    minimum = min(hypot(*SPLIT["offset"](a, b)) for a, b in combinations(images, 2)
                  if a["group"] != b["group"])
    assert minimum >= 210
    nominal = scores(images)
    groups = {r["group"]: r for r in read("summary.csv")}
    tracks = read("tracks.csv")
    pairs = read("pairs.csv")
    assert len(pairs) == 3 and {p["year"] for p in pairs} == {"2024", "2025", "2026"}
    assert len(groups) == 6 and len(images) == 151
    samples = {key: [r for r in images if r["group"] == key] for key in groups}
    for key, group in groups.items():
        kept = samples[key]
        assert int(group["frames"]) == len(kept)
        assert int(group["dates"]) == len({SPLIT["night"](r) for r in kept})
        validate(group, tracks, nominal)
    for pair in pairs:
        a, b = [pair["year"] + suffix for suffix in "ab"]
        x, y = position(samples[a]), position(samples[b])
        east, north = SPLIT["offset"](x, y)
        close(east, pair["forecast_e"])
        close(north, pair["forecast_n"])
        close(y["mjd_mid"] - x["mjd_mid"], pair["days"])
        nearest = min(hypot(*SPLIT["offset"](r, s)) for r in samples[a] for s in samples[b])
        close(nearest, pair["nearest_as"])
        first, last = groups[a], groups[b]
        if "inconclusive" in (first["outcome"], last["outcome"]):
            assert pair["outcome"] == "inconclusive"
            continue
        vector = [float(last[k]) - float(first[k]) for k in ("dx", "dy")]
        close(pair["offset_gap_as"], hypot(*vector))
        for axis, diff in zip(("e", "n"), vector):
            close(float(pair["forecast_" + axis]) + diff, pair["adjusted_" + axis])
        repeats = first["outcome"] == last["outcome"] == "positive" and hypot(*vector) <= 1
        assert repeats == (pair["outcome"] == "repeated")
        print(pair["year"], pair["outcome"], "offset difference", pair["offset_gap_as"])


if __name__ == "__main__":
    main()
