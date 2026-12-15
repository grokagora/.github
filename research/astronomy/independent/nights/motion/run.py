"""Fit free motion and stationary profiles on the same C024 DECam pixels."""

import argparse
import csv
import io
import warnings
from itertools import groupby
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import FITSFixedWarning, WCS
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
GRID = np.mgrid[-4:5, -4:5].reshape(2, -1).T * 10
HEADER = ("date east north frames minutes pred_e pred_n pred_arcsec "
          "mid_e mid_n fit_e fit_n error_arcsec first last improvement flag")


def nights():
    with (HERE.parent / "predictions.csv").open(newline="") as stream:
        rows = sorted(csv.DictReader(stream), key=lambda r: float(r["mjd_mid"]))
    grouping = groupby(rows, key=lambda r: r["utc_mid"][:10])
    groups = {date: list(night) for date, night in grouping}
    if len(rows) != 27 or len(groups) != 17 or any(r["expnum"] in {"953779", "954075"} for r in rows):
        raise ValueError("Unexpected archive sample")
    return {date: rows for date, rows in groups.items() if len(rows) > 1}


def patches(row, path, center, scale):
    origins = center + GRID / scale
    with fits.open(path) as hdus:
        head, detector = hdus
        h = head.header
        time = h["MJD-OBS"] + h["EXPTIME"] / 172800
        if (str(h["EXPNUM"]) != row["expnum"] or detector.name != row["detector"]
                or str(detector.header["CCDNUM"]) != row["ccdnum"]
                or abs(detector.header["FWHM"] - float(row["fwhm_px"])) > 1e-5
                or abs(time - float(row["mjd_mid"])) * 86400 > 0.1):
            raise ValueError(f"Incorrect metadata for {row['expnum']}")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", FITSFixedWarning)
            plate = WCS(detector.header)
        data = detector.data
        fwhm = float(row["fwhm_px"])
    pixels = plate.all_world2pix(origins, 0)
    # Transform arcseconds in the local sky plane to pixel vectors.
    steps = []
    for step in np.diag(0.1 / scale):
        diff = plate.all_world2pix(origins + step, 0) - plate.all_world2pix(origins - step, 0)
        steps.append(diff / 0.2)
    transform = np.stack(steps, axis=-1)
    height, width = data.shape
    for (x, y), matrix in zip(pixels, transform, strict=True):
        i, j = round(x), round(y)
        if i < 17 or j < 17 or i + 17 >= width or j + 17 >= height:
            yield None
            continue
        dy, dx = np.mgrid[j-17:j+18, i-17:i+18]
        counts = data[dy, dx].astype(float).ravel()
        noise = 1.4826 * np.median(np.abs(counts - np.median(counts)))
        if not np.isfinite(noise) or noise <= 0:
            yield None
            continue
        points = np.column_stack((dx.ravel()-x, dy.ravel()-y))
        yield points, matrix, (counts - counts.mean()) / noise, fwhm / 2.35482


def fit_pixels(patch, times, expected):
    points, transforms, counts, widths = map(np.array, zip(*patch))
    weights = (1 / widths**2)[:, None]

    def profile(parameters):
        sky = parameters[:2] + times[:, None] * parameters[2:]
        pixels = np.einsum("fij,fj->fi", transforms, sky)
        delta = points - pixels[:, None]
        g = np.exp(-0.5 * weights * np.einsum("fpi,fpi->fp", delta, delta))
        centered = g - g.mean(axis=1, keepdims=True)
        norm = np.sum(centered**2, axis=1) + 1e-20
        flux = (np.sum(counts * centered, axis=1) / norm).clip(0)
        contrast = flux * np.sqrt(norm)
        # With flux and sky profiled out, their derivatives vanish from the gradient.
        residual = counts - flux[:, None] * centered
        derivative = -2 * flux[:, None] * weights * np.einsum("fp,fpi->fi", residual * g, delta)
        gradient = np.einsum("fij,fi->fj", transforms, derivative)
        return -contrast @ contrast, np.r_[gradient.sum(axis=0), times @ gradient], contrast

    def fixed(origin):
        value, gradient, _ = profile(np.r_[origin, 0., 0.])
        return value, gradient[:2]

    def best(function, starts):
        solutions = [minimize(function, start, jac=True, method="BFGS",
                              options={"gtol": 1e-4, "maxiter": 150}) for start in starts]
        result = min(solutions, key=lambda r: r.fun)
        if not result.success and np.linalg.norm(result.jac) > 0.01:
            # At patch edges the normalized template can flatten to a ridge.
            retry = minimize(lambda x: function(x)[0], result.x, method="Powell")
            if not retry.success:
                raise RuntimeError(retry.message)
            if retry.fun < result.fun:
                return retry
        return result

    zero = np.zeros(2)
    still = best(fixed, [zero, -expected/2, expected/2])
    free = best(lambda p: profile(p)[:2],
                [np.r_[still.x, zero], np.r_[zero, expected], np.r_[zero, -expected]])
    return free.x, profile(free.x)[2], still.fun - free.fun


def trials(date, rows, cache):
    epochs = np.array([float(r["mjd_mid"]) for r in rows])
    places = np.array([[float(r["ra_deg"]), float(r["dec_deg"])] for r in rows])
    center = places[[0, -1]].mean(axis=0)
    scale = np.array([np.cos(np.deg2rad(center[1])), 1.]) * 3600
    expected = (places[-1] - places[0]) * scale
    distance = np.linalg.norm(expected)
    times = (epochs - epochs[0]) / np.ptp(epochs) - 0.5
    stamps = [patches(r, cache / f"{r['expnum']}.fits", center, scale) for r in rows]
    for shift, frames in zip(GRID, zip(*stamps, strict=True), strict=True):
        if any(f is None for f in frames):
            continue
        line, contrast, gain = fit_pixels(frames, times, expected)
        error = np.linalg.norm(line[2:] - expected)
        flag = (distance >= 1 and np.linalg.norm(line[:2]) <= 1.2 and error <= 0.6
                and min(contrast[0], contrast[-1]) >= 3 and gain >= 9)
        yield [date, *shift, len(rows), np.ptp(epochs) * 1440, *expected, distance,
               *line, error, contrast[0], contrast[-1], gain, int(flag)]


def write(name, rows, check):
    path = HERE / name
    data = io.StringIO()
    table = csv.writer(data, lineterminator="\n")
    table.writerow(HEADER.split())
    for row in rows:
        table.writerow([f"{v:.5f}" if isinstance(v, float) else v for v in row])
    if check:
        with path.open(newline="") as stream:
            expected = list(csv.reader(stream))
        actual = list(csv.reader(io.StringIO(data.getvalue())))
        for old, new in zip(expected, actual, strict=True):
            if old == new:
                continue
            if old[:4] != new[:4] or old[-1] != new[-1]:
                raise ValueError(f"{name} changed at {old[:3]}")
            np.testing.assert_allclose(np.array(old[4:-1], float), np.array(new[4:-1], float),
                                       atol=0.001, rtol=0)
        print("Verified", name)
    else:
        path.write_text(data.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--cache", type=Path, default=HERE.parent / ".raw")
    parser.add_argument("--night", help="inspect a single night without changing output files")
    args = parser.parse_args()
    groups = nights()
    if args.night:
        groups = {args.night: groups[args.night]}
    targets, controls = [], []
    for date, rows in groups.items():
        results = list(trials(date, rows, args.cache))
        target, = [r for r in results if r[1] == r[2] == 0]
        comparison = [r for r in results if r[1] != 0 or r[2] != 0]
        print(date, np.round(target[4:], 4), f"comparisons {sum(r[-1] for r in comparison)}/{len(comparison)}")
        targets.append(target)
        controls.extend(comparison)
    if not args.night:
        write("motion.csv", targets, args.check)
        write("controls.csv", controls, args.check)


if __name__ == "__main__":
    main()
