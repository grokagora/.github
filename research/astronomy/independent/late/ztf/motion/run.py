"""Cross-predict Palomar tracks using rates, offsets and annual parallax corrections."""

import argparse
import csv
import io
import itertools
import runpy
from pathlib import Path

import numpy as np
from astropy.coordinates import get_body_barycentric
from astropy.time import Time
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / "measure.py"))
GRID, TARGET = BASE["GRID"], BASE["TARGET"]
INITIAL = np.array(list(itertools.product(range(-2, 3), repeat=5)), dtype=float)
NEAR = np.array(list(itertools.product(range(-1, 2), repeat=5)), dtype=float)


def basis(rows, epoch):
    mjd, ra, dec = np.array([[float(r[k]) for k in ("mjd_mid", "ra", "dec")] for r in rows]).T
    x, y, z = get_body_barycentric("earth", Time(mjd, format="mjd"), ephemeris="builtin").xyz.to_value("au")
    ra, dec = np.deg2rad(ra), np.deg2rad(dec)
    phase = (mjd - epoch) / 365.25
    matrix = np.zeros((len(rows), 2, 5))
    matrix[:, 0, 0] = matrix[:, 1, 1] = 1
    matrix[:, 0, 2] = matrix[:, 1, 3] = phase
    matrix[:, 0, 4] = x*np.sin(ra) - y*np.cos(ra)
    matrix[:, 1, 4] = (x*np.cos(ra) + y*np.sin(ra))*np.sin(dec) - z*np.cos(dec)
    return matrix


class Fold:
    def __init__(self, rows, features):
        self.frames = []
        self.omitted = []
        self.count = len(rows)
        self.total = sum(float(r["weight"])**2 for r in rows)
        for row, matrix in zip(rows, features, strict=True):
            try:
                frame = BASE["Frame"](row)
            except (OSError, KeyError, ValueError) as error:
                self.omitted.append([row["expid"], type(error).__name__])
                continue
            def pixels(offset):
                return frame.plate.all_world2pix(frame.position + (GRID + offset)/frame.degree, 0)
            centers = pixels(0)
            jac = np.stack([pixels(e) - centers for e in np.eye(2)], axis=2)
            self.frames.append((frame, float(row["weight"]), matrix, centers, jac))
        if len(self.frames) < 0.85*self.count:
            raise ValueError(f"Inconclusive: {len(self.frames)} of {self.count} frames available")

    def score(self, params, exact=False):
        shape = (len(GRID), params.shape[-2])
        count = np.zeros(shape, dtype=int)
        weight = np.zeros(shape)
        signal = np.zeros(shape)
        for frame, w, matrix, centers, jac in self.frames:
            if exact:
                offsets = GRID[:, None] + params @ matrix.T
                sample = frame.sample(offsets.reshape(-1, 2)).reshape(shape)
            else:
                trans = jac @ matrix
                xy = params @ trans.transpose(0, 2, 1) + centers[:, None]
                sample = map_coordinates(frame.image, xy[..., ::-1].transpose(2, 0, 1),
                                         order=1, cval=np.nan).clip(-4, 4)
            valid = np.isfinite(sample)
            count += valid
            weight += valid * w**2
            signal += np.where(valid, sample*w, 0)
        covered = (count >= 0.85*self.count) & (weight >= 0.85*self.total)
        return np.where(covered, signal/np.sqrt(weight.clip(1e-12)), np.nan)

    def train(self):
        params = np.broadcast_to(INITIAL, (len(GRID), *INITIAL.shape))
        for step in (0.5, 0.25, None):
            values = self.score(params)
            values[np.any(abs(params) > 2, axis=2)] = np.nan
            winner = np.argmax(np.where(np.isfinite(values), values, -np.inf), axis=1)
            fit = params[np.arange(len(GRID)), winner]
            fit[~np.any(np.isfinite(values), axis=1)] = np.nan
            if step is None:
                return fit
            params = fit[:, None] + NEAR * step


def fmt(number):
    return f"{number:.9f}" if np.isfinite(number) else ""


def experiment(rows, epoch):
    design = basis(rows, epoch)
    folds = []
    for k in (0, 1):
        chosen = np.array([int(r["fold"]) == k for r in rows])
        folds.append(Fold([r for r, keep in zip(rows, chosen) if keep], design[chosen]))
    centers = np.array([f.score(np.zeros((1, 5)), True)[:, 0] for f in folds])
    fits = np.array([f.train() for f in folds])
    predicted = np.array([f.score(fits[1-i, :, None], True)[:, 0] for i, f in enumerate(folds)])
    controls = np.arange(len(GRID)) != TARGET
    eligible = np.all(np.isfinite(centers) & np.isfinite(predicted), axis=0)
    common = controls & eligible
    if not eligible[TARGET] or common.sum() < 110:
        raise ValueError("Inconclusive cross-prediction coverage")
    for i in range(2):
        median, scale = BASE["location_scale"](centers[i, controls])
        centers[i] = (centers[i] - median) / scale
        predicted[i] = (predicted[i] - median) / scale
    combined = predicted.sum(axis=0) / np.sqrt(2)
    rms = np.sqrt(np.mean(np.sum(((fits[0]-fits[1]) @ design.transpose(0, 2, 1))**2, axis=2), axis=0))
    scores = np.vstack([predicted, combined])
    rivals = (scores[:, common] >= scores[:, TARGET, None]).sum(axis=1)
    passed = (np.all(predicted[:, TARGET] >= 3) and np.all(rivals[:2] <= 1)
              and combined[TARGET] >= 5 and rivals[2] == 0 and rms[TARGET] <= 1.5)
    print("available", [len(f.frames) for f in folds], "common controls", common.sum())
    print("held out and combined", scores[:, TARGET].round(3), "rivals", rivals,
          "rms", round(rms[TARGET], 3), "pass", bool(passed))
    print("coefficients by training fold", fits[:, TARGET])
    table = io.StringIO()
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(["east", "north", "eligible", *[f"{a}{i}" for i in range(2) for a in "ENuvp"],
                     "center0", "center1", "held0", "held1", "combined", "rms"])
    for j, xy in enumerate(GRID):
        vals = [*fits[:, j].ravel(), *centers[:, j], *scores[:, j], rms[j]]
        writer.writerow([*xy, int(eligible[j]), *map(fmt, vals)])
    for fold in folds:
        if fold.omitted:
            print("omitted", fold.omitted)
    return table.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=["primary", "secondary"])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    early = args.sample == "primary"
    with (HERE / "manifest.csv").open(newline="") as stream:
        sample = [r for r in csv.DictReader(stream) if (r["year"] <= "2023") == early]
    result = experiment(sample, 59765 if early else 60861)
    path = HERE / (args.sample + ".csv")
    if args.check:
        if result != path.read_text():
            raise SystemExit("Results changed")
    else:
        path.write_text(result)
