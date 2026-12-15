"""Subtract the two epochs at both endpoints of each forecast displacement."""

import argparse
import csv
import io
import itertools
import runpy
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / "measure.py"))
GRID = np.mgrid[-4:5, -4:5].reshape(2, -1).T * 5
TARGET = len(GRID) // 2
STEPS = np.mgrid[-24:25, -24:25].reshape(2, -1).T
NORM = (STEPS**2).sum(axis=1)
SEARCH = STEPS[(100 <= NORM) & (NORM <= 576)] / 20
NOMINAL = int(np.flatnonzero(np.all(SEARCH == [1, 0], axis=1))[0])


def pairs():
    eligible = []
    for first, last in itertools.combinations(BASE["FETCH"]["rows"](), 2):
        days = float(last["mjd_mid"]) - float(first["mjd_mid"])
        if first["filter"] != last["filter"] or not 0.5 < days < 9:
            continue
        coords = np.array([[float(r["ra"]), float(r["dec"])] for r in (first, last)])
        center = coords.mean(axis=0)
        scale = np.array([np.cos(np.radians(center[1])), 1.0]) * 3600
        delta = (coords[1]-coords[0]) * scale
        if not 6 < np.linalg.norm(delta) < 33:
            continue
        weight = 1/sum(float(r["weight"])**-2 for r in (first, last))
        eligible.append((weight, first, last, center, scale, delta))
    used = set()
    for item in sorted(eligible, key=lambda x: (-x[0], int(x[1]["expid"]), int(x[2]["expid"]))):
        ids = {item[1]["expid"], item[2]["expid"]}
        if not ids & used:
            used.update(ids)
            yield item


def evaluate(pair):
    _, first, last, center, scale, delta = pair
    shift = SEARCH @ np.array([delta, [-delta[1], delta[0]]])
    sky = (center + (GRID[:, None, None] + np.array([-0.5, 0.5])[:, None]*shift[:, None]) / scale)
    samples = []
    for row in (first, last):
        frame = BASE["Frame"](row)
        offsets = (sky.reshape(-1, 2) - frame.position) * frame.degree
        samples.append(frame.sample(offsets).reshape(sky.shape[:-1]) / float(row["weight"]))
    diff = samples[0] - samples[1]
    return diff[..., 0] - diff[..., 1]


def score(x, weights):
    valid = np.isfinite(x)
    w = weights.reshape((-1,) + (1,)*(x.ndim-1))
    total = np.sum(valid * w, axis=0)
    enough = (valid.mean(axis=0) >= 0.85) & (total >= 0.85*weights.sum())
    values = np.nansum(x*w, axis=0) / np.sqrt(2*total.clip(min=1e-12))
    return np.where(enough, values, np.nan)


def write(name, header, rows, check):
    output = io.StringIO()
    table = csv.writer(output, lineterminator="\n")
    table.writerow(header.split())
    for row in rows:
        table.writerow([f"{v:.9f}" if isinstance(v, float) else v for v in row])
    path = HERE / name
    if check:
        if path.read_text() != output.getvalue():
            raise ValueError(f"{name} changed")
    else:
        path.write_text(output.getvalue())


def run(check):
    selected = list(pairs())
    weights = np.array([p[0] for p in selected])
    years = np.array([p[1]["year"] for p in selected])
    values = np.stack([evaluate(p) for p in selected])
    raw = score(values, weights)
    if not np.allclose(raw, -raw[:, ::-1], atol=1e-7, equal_nan=True):
        raise ValueError("Direction reversal failed")
    eligible = np.isfinite(raw[:, NOMINAL]) & (np.isfinite(raw).mean(axis=1) >= 0.95)
    control = eligible & (np.arange(len(GRID)) != TARGET)
    if not eligible[TARGET] or control.sum() < 72:
        raise ValueError(f"Insufficient coverage: {control.sum()} controls")
    median, scale = BASE["location_scale"](raw[control, NOMINAL])
    contrast = (raw - median)/scale
    best = np.argmax(np.where(np.isfinite(contrast), contrast, -np.inf), axis=1)
    peak = contrast[np.arange(len(GRID)), best]
    annual = []
    for year in sorted(set(years)):
        ix = years == year
        z = score(values[ix, TARGET, NOMINAL], weights[ix])
        annual.append((year, ix.sum(), float(z)))
    counts = [np.count_nonzero(z[control] >= z[TARGET]) for z in (contrast[:, NOMINAL], peak)]
    nominal = contrast[TARGET, NOMINAL]
    velocity = SEARCH[best[TARGET]]
    fit_error = np.linalg.norm(velocity-[1,0])
    fixed = nominal >= 3 and not counts[0] and sum(a[2] > 0 for a in annual) >= 2
    print("annual", annual, "controls", control.sum())
    print("nominal", nominal, "peak", peak[TARGET], "rivals", counts, "multiplier", velocity)
    print("fixed", bool(fixed), "joint", bool(fixed and not counts[1] and fit_error <= 0.2))
    write("pairs.csv", "year first last filter weight east north contrast",
          ([a["year"], a["expid"], b["expid"], a["filter"], w, *d, values[i, TARGET, NOMINAL]]
           for i, (w, a, b, _, _, d) in enumerate(selected)), check)
    write("tracks.csv", "east north eligible coverage raw nominal a b peak",
          ([*xy, int(eligible[i]), np.isfinite(raw[i]).mean(), raw[i, NOMINAL], contrast[i, NOMINAL],
            *SEARCH[best[i]], peak[i]] for i, xy in enumerate(GRID)), check)
    write("target.csv", "a b raw contrast",
          ([*v, raw[TARGET, i], contrast[TARGET, i]] for i, v in enumerate(SEARCH)), check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    run(parser.parse_args().check)
