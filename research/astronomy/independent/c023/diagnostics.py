"""Exploratory checks after the locked C023 tests. No result here updates a forecast."""

import argparse
import csv
import runpy
from pathlib import Path

import numpy as np
from astropy.io import fits
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent
TEST = runpy.run_path(str(ROOT / "measure.py"))
SAVE = TEST["save"]


def line(frames, offset, velocity):
    """Fit one tangent-plane position and velocity, profiling out flux and sky per frame."""
    ref = frames[15]
    origin = ref.position + offset / [3600 * ref.cos, 3600]
    t0 = float(ref.row["mjd_mid"])
    patches = []
    for frame in frames:
        image, header = fits.getdata(ROOT / ".cutouts" / frame.row["name"], header=True)
        hours = (float(frame.row["mjd_mid"]) - t0) * 24
        x, y = frame.plate.world_to_pixel_values(*origin)
        step = 0.1
        tangent = np.array([frame.plate.world_to_pixel_values(*(origin + shift))
                            for shift in np.diag([step/(3600*ref.cos), step/3600])])
        matrix = (tangent - [x, y]).T / step
        ix, iy = round(float(x)), round(float(y))
        j, i = np.mgrid[iy-13:iy+14, ix-13:ix+14]
        data = image[j, i].ravel().astype(float)
        noise = 1.4826 * np.median(np.abs(image - np.median(image)))
        points = np.column_stack((i.ravel() - x, j.ravel() - y))
        patches.append((hours, matrix, points, data - data.mean(), noise, header["FWHM"]/2.35482))

    def error(params):
        errors = []
        for dt, matrix, points, counts, noise, width in patches:
            xy = matrix @ (params[:2] + dt * params[2:])
            template = np.exp(-0.5 * np.sum((points - xy)**2, axis=1) / width**2)
            template -= template.mean()
            amplitude = max(0, (template @ counts) / (template @ template))
            errors.append((counts - amplitude * template) / noise)
        return np.concatenate(errors)

    moving = least_squares(error, np.r_[0., 0., velocity])
    fixed = least_squares(lambda p: error(np.r_[p, 0., 0.]), [0., 0.])
    if not moving.success or not fixed.success:
        raise ValueError("Motion fit failed")
    best = origin + moving.x[:2] / [3600 * ref.cos, 3600]
    return [*best, *moving.x[2:], 2*(fixed.cost-moving.cost)]


def diagnostics(check):
    frames = TEST["images"](TEST["PRIMARY"])
    dt = (float(frames[-1].row["mjd_mid"]) - float(frames[0].row["mjd_mid"])) * 24
    velocity = (frames[-1].position - frames[0].position) * [3600*frames[15].cos, 3600] / dt
    offset = TEST["selected_offset"]()
    with (ROOT / "peaks.csv").open(newline="") as stream:
        comparisons = [r for r in csv.DictReader(stream)
                       if r["strip"] != "0" and float(r["stationary"]) >= 25]
    results = [["target", *line(frames, offset, velocity)]]
    for row in comparisons:
        origin = np.array([float(row["east"]), float(row["north"])])
        results.append([row["strip"], *line(frames, origin, np.zeros(2))])
    print("Predicted motion", velocity, "arcsec/h")
    print("Fitted reference position and motion", results[0])
    SAVE("motion.csv", "strip ra dec east_per_hour north_per_hour improvement", results, check)

    trial = []
    for row in TEST["ROWS"]:
        if row["frame"][4:] in TEST["FETCH"]["TRANSFER"] + TEST["FETCH"]["EXTRA"]:
            trial.append(TEST["Image"](row))
    extra = next(frame for frame in trial if "250930" in frame.row["frame"])
    outcomes, _ = TEST["transfer"]([extra], offset, controls=True)
    windows = [[*r[:6], r[-1]] for r in outcomes]
    SAVE("september.csv", "east north valid peak_e peak_n score passed", windows, check)

    diagnostics = []
    for frame in frames + trial:
        row = frame.row
        header = fits.getheader(ROOT / ".cutouts" / row["name"])
        shift = offset
        if frame in trial:
            gain = np.array([float(row[k]) for k in ("ee", "en", "ne", "nn")]).reshape(2, 2)
            shift = gain @ offset
        center = frame.sample(shift[None])[0]
        diagnostics.append([row["frame"], row["name"].split("_")[4], header.get("PHOTDPTH", ""),
                            header["MAGZERO"], header["FWHM"] * np.mean(frame.scale),
                            center if np.isfinite(center) else ""])
    SAVE("depth.csv", "frame band photdpth magzero fwhm_arcsec center_score", diagnostics, check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    diagnostics(parser.parse_args().check)
