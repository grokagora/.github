"""Recompute the original ZTF filter and search separately for each fixed group."""

import argparse
import csv
import io
from math import hypot, sqrt
from pathlib import Path
import runpy

import numpy as np

HERE = Path(__file__).resolve().parent
SPLIT = runpy.run_path(str(HERE / "split.py"))
ANNUAL = runpy.run_path(str(HERE.parent / "measure.py"))
GRID, DISK = ANNUAL["GRID"], ANNUAL["DISK"]
CENTER, TARGET = ANNUAL["ORIGIN"], ANNUAL["TARGET"]
SAMPLES = (GRID[:, None, :] + DISK).reshape(-1, 2)


def pixels(rows):
    values = np.full((len(rows), len(GRID), len(DISK)), np.nan)
    for i, row in enumerate(rows):
        try:
            frame = ANNUAL["Frame"](row)
            values[i] = frame.sample(SAMPLES).reshape(len(GRID), len(DISK))
        except (OSError, KeyError, ValueError) as err:
            print("Omitted", row["expid"], type(err).__name__, flush=True)
    return values


def group(key, rows, tracks):
    values = pixels(rows)
    weights = np.array([float(r["weight"]) for r in rows])[:, None, None]
    valid = np.isfinite(values)
    norm = np.sum(valid * weights**2, axis=0)
    eligible = (64 * valid.sum(axis=0) >= 52 * len(rows)) & (norm >= 0.8 * np.sum(weights**2))
    raw = np.nansum(values * weights, axis=0) / np.sqrt(norm.clip(1e-12))
    accepted = eligible[:, CENTER] & (eligible.mean(axis=1) >= 0.90)
    controls = accepted.copy()
    controls[TARGET] = False
    count = int(controls.sum())
    record = [key, len(rows), len({SPLIT["night"](r) for r in rows}), count]
    if count < 100 or not accepted[TARGET]:
        return [*record, *([""] * 8), "inconclusive"], None
    median, scatter = ANNUAL["location_scale"](raw[controls, CENTER])
    scores = np.where(eligible, (raw - median) / scatter, -np.inf)
    best = scores.argmax(axis=1)
    peak = scores[np.arange(len(GRID)), best]
    centers = scores[:, CENTER]
    for i, (east, north) in enumerate(GRID):
        fields = [centers[i], *DISK[best[i]], peak[i]] if accepted[i] else [""] * 4
        tracks.append([key, east, north, eligible[i].sum(), *fields])
    center_count = int(np.sum(centers[controls] >= centers[TARGET]))
    peak_count = int(np.sum(peak[controls] >= peak[TARGET]))
    positive = center_count <= 0.05 * count and peak[TARGET] >= 5 / sqrt(2) and peak_count == 0
    delta = DISK[best[TARGET]]
    record.extend([median, scatter, centers[TARGET], center_count, *delta, peak[TARGET], peak_count,
                   "positive" if positive else "failed"])
    return record, delta


def average(rows):
    coords = np.array([[r[k] for k in ("mjd_mid", "ra", "dec")] for r in rows], float)
    values = np.average(coords, axis=0, weights=[SPLIT["weight"](r) for r in rows])
    return dict(zip(("mjd_mid", "ra", "dec"), values, strict=True))


def compare(year, groups, records):
    a, b = year + "a", year + "b"
    first, second = groups[a], groups[b]
    x, y = average(first), average(second)
    nearest = min(hypot(*SPLIT["offset"](r, s)) for r in first for s in second)
    days = y["mjd_mid"] - x["mjd_mid"]
    direction = np.array(SPLIT["offset"](x, y))
    row = [year, days, nearest, *direction]
    (early, da), (late, db) = records[a], records[b]
    if da is None or db is None:
        return [*row, "", "", "", "inconclusive"]
    difference = np.linalg.norm(db - da)
    repeat = early[-1] == late[-1] == "positive" and difference <= 1
    return [*row, *(direction + db - da), difference, "repeated" if repeat else "failed"]


def table(name, header, rows, args):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header.split())
    for row in rows:
        writer.writerow([f"{v:.8f}" if isinstance(v, float) else v for v in row])
    content = stream.getvalue()
    if name != "tracks.csv":
        print(content, end="")
    if args.year:
        return
    if args.check:
        if content != (HERE / name).read_text():
            raise SystemExit(f"{name} changed")
    else:
        (HERE / name).write_text(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--year", choices=("2024", "2025", "2026"), help="preview a year without writing")
    args = parser.parse_args()
    if SPLIT["save"]() != (HERE / "groups.csv").read_text():
        raise SystemExit("Selection changed")
    images, omit = SPLIT["split"]()
    years = [args.year] if args.year else ["2024", "2025", "2026"]
    groups = {year + half: [] for year in years for half in "ab"}
    for r in images:
        if r["year"] in years and SPLIT["night"](r) not in omit:
            groups[r["group"]].append(r)
    tracks = []
    records = {key: group(key, rows, tracks) for key, rows in groups.items()}
    pairs = [compare(year, groups, records) for year in years]
    table("tracks.csv", "group east north valid center dx dy peak", tracks, args)
    table("summary.csv", "group frames dates controls median scatter center center_ge dx dy peak peak_ge outcome",
          [r for r, _ in records.values()], args)
    table("pairs.csv", "year days nearest_as forecast_e forecast_n adjusted_e adjusted_n offset_gap_as outcome", pairs, args)


if __name__ == "__main__":
    main()
