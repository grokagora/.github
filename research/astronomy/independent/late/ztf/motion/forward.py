"""Carry the mean early correction to every later epoch without re-optimizing."""
import argparse
import csv
import io
from pathlib import Path

import numpy as np

from run import BASE, GRID, TARGET, basis, fmt

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def evaluate(sample, weights):
    valid = np.isfinite(sample)
    norm = valid.T @ (weights**2)
    eligible = ((valid.sum(axis=0) >= .85*len(weights)) & (norm >= .85*(weights @ weights)))
    values = np.nansum(sample * weights[:, None], axis=0) / np.sqrt(norm.clip(1e-12))
    controls = eligible & (np.arange(len(GRID)) != TARGET)
    if not eligible[TARGET] or controls.sum() < 110:
        return np.full(len(GRID), np.nan), int(controls.sum()), None
    median, scale = BASE["location_scale"](values[controls])
    scores = np.where(eligible, (values - median)/scale, np.nan)
    return scores, int(controls.sum()), int(np.sum(scores[controls] >= scores[TARGET]))


def report():
    early = read("primary.csv")
    if [(int(r["east"]), int(r["north"])) for r in early] != list(map(tuple, GRID)):
        raise ValueError("Unexpected control positions")
    params = np.array([[[float(r[k+f]) for k in "ENuvp"] for f in "01"] for r in early]).mean(axis=1)
    rows = [r for r in read("manifest.csv") if r["year"] >= "2024"]
    weights = np.array([float(r["weight"]) for r in rows])
    dates = np.array([int(float(r["mjd_mid"])) for r in rows])
    years = np.array([r["year"] for r in rows])
    data = np.full((2, len(rows), len(GRID)), np.nan)
    for i, (row, design) in enumerate(zip(rows, basis(rows, 59765), strict=True)):
        try:
            frame = BASE["Frame"](row)
        except (OSError, KeyError, ValueError) as error:
            print("omitted", row["expid"], type(error).__name__)
            continue
        data[0, i] = frame.sample(GRID + params @ design.T)
        data[1, i] = frame.sample(GRID)

    output = io.StringIO()
    table = csv.writer(output, lineterminator="\n")
    table.writerow(["sample", "path", "frames", "controls", "rivals", "score", "best_control"])
    sets = [("all", np.ones(len(rows), dtype=bool))]
    sets.extend((y, years == y) for y in np.unique(years))
    sets.extend((f"omit-{d}", dates != d) for d in np.unique(dates))
    tracks = []
    for name, keep in sets:
        for mode, samples in zip(("forward", "original"), data, strict=True):
            scores, count, rivals = evaluate(samples[keep], weights[keep])
            other = np.delete(scores, TARGET)
            best = np.nanmax(other) if rivals is not None else np.nan
            table.writerow([name, mode, keep.sum(), count, rivals, fmt(scores[TARGET]), fmt(best)])
            if name == "all":
                tracks.append(scores)
    detail = io.StringIO()
    writer = csv.writer(detail, lineterminator="\n")
    writer.writerow(["east", "north", "forward", "original"])
    for xy, values in zip(GRID, np.array(tracks).T, strict=True):
        writer.writerow([*xy, *map(fmt, values)])
    return {"forward.csv": output.getvalue(), "paths.csv": detail.getvalue()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, content in report().items():
        if args.check:
            if (HERE / name).read_text() != content:
                raise SystemExit(f"{name} changed")
        else:
            (HERE / name).write_text(content)
