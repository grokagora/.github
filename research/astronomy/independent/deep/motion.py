"""Exploratory centroid check after unblinding. Use a single sky patch all night."""

import csv
import io
import sys

import numpy as np
from astropy.io import fits
from scipy.optimize import least_squares

from measure import ROOT, RAW, calibration


def centroid(image, xy, width=None):
    x, y = np.round(xy).astype(int) - 1
    region = image[y-16:y+17, x-16:x+17].astype(float)
    if region.shape != (33, 33) or region.max() >= 50000:
        return None
    iy, ix = np.mgrid[-16:17, -16:17]
    border = region[np.hypot(ix, iy) >= 13]
    level = np.median(border)
    noise = np.median(np.abs(border - level)) * 1.4826
    peak = np.max(region[np.hypot(ix, iy) <= 4]) - level
    if noise <= 0 or peak <= 0:
        return None

    def residual(p):
        a, b, background, height = p[:4]
        sigma = width if width is not None else p[4]
        d2 = (ix - a)**2 + (iy - b)**2
        return ((background + height * np.exp(-0.5 * d2 / sigma**2) - region) / noise).ravel()

    start = [0, 0, level, peak]
    lo = [-6, -6, -np.inf, 0]
    hi = [6, 6, np.inf, np.inf]
    if width is None:
        start.append(2)
        lo.append(0.9)
        hi.append(8)
    fit = least_squares(residual, start, bounds=(lo, hi))
    sigma = width if width is not None else fit.x[4]
    sn = fit.x[3] * np.sqrt(np.pi) * sigma / noise
    return fit.x[:2] + [x+1, y+1], sigma, sn


def span(times, offsets):
    x = times - np.mean(times)
    return (x @ offsets) / (x @ x) * np.ptp(times)


def analyze(rows, peak, table):
    name = rows[0]["field"]
    time = np.array([float(r["mjd_mid_utc"]) for r in rows])
    sky = np.array([[float(r["ra_deg"]), float(r["dec_deg"])] for r in rows])
    scale = np.array([np.cos(np.radians(sky[0, 1])), 1.0]) * 3600
    patch = np.mean(sky, axis=0) + peak / scale
    data = np.genfromtxt(RAW / (name + ".csv"), delimiter=",", names=True)
    years = (np.mean(time) - 57388.5) / 365.25
    catalog = np.column_stack((data["ra"], data["dec"]))
    pm = np.nan_to_num(np.column_stack((data["pmra"], data["pmdec"])))
    delta = (catalog - patch) * scale + pm * years * 0.001
    nearby = np.linalg.norm(delta, axis=1)
    delta = delta[(nearby > 10) & (nearby < 220)]
    targets, controls = [], []
    for row, expected, mjd in zip(rows, sky, time):
        _, _, xy, matrix, *_ = calibration(row)
        origin = xy + ((patch - expected) * scale) @ matrix
        with fits.open(RAW / f"{row['frame']}-{row['ext']}.fits") as h:
            image = h[-1].data
        offsets = np.full_like(delta, np.nan)
        widths = []
        for j, guess in enumerate(origin + delta @ matrix):
            if not (51 < guess[0] < 2062 and 19 < guess[1] < 4594):
                continue
            star = centroid(image, guess)
            if star and star[2] >= 15 and 1 < star[1] < 7.5 and np.linalg.norm(star[0] - guess) < 4:
                widths.append(star[1])
                offsets[j] = (star[0] - guess) @ np.linalg.inv(matrix)
        if not widths:
            raise ValueError(f"No usable PSF stars for {row['frame']}")
        controls.append(offsets)
        center, width, sn = centroid(image, origin, np.median(widths))
        offset = (center - origin) @ np.linalg.inv(matrix)
        targets.append(offset)
        table.writerow([name, row["frame"], f"{mjd:.9f}", len(widths), f"{width:.3f}",
                        f"{sn:.2f}", *[f"{a:.9f}" for a in patch + offset / scale],
                        *[f"{v:.3f}" for v in (patch - expected) * scale + offset]])
    controls = np.stack(controls)
    common = np.isfinite(controls).all(axis=(0, 2))
    controls = controls[:, common]
    shift = np.median(controls, axis=1)
    omissions = []
    for i in range(len(time)):
        reduced = np.delete(time, i)
        omissions.append(span(reduced, np.delete(targets, i, axis=0)) * np.ptp(time) / np.ptp(reduced))
    print("Leave-one-out shifts over the original span", np.round(omissions, 3))
    print("Predicted, endpoints", (sky[-1] - sky[0]) * scale)
    print("Measured, regression", span(time, targets))
    print("Measured minus local comparison shift", span(time, targets - shift))
    print("Shared stars", len(controls[0]), "stellar spans", [span(time, c).round(3) for c in controls.transpose(1, 0, 2)])


def main():
    with (ROOT / "predictions.csv").open() as stream:
        rows = [r for r in csv.DictReader(stream) if r["role"] == "test"]
    with (ROOT / "controls.csv").open() as stream:
        peaks = {r["field"]: np.array([float(r["peak_east"]), float(r["peak_north"])])
                 for r in csv.DictReader(stream) if r["east"] == r["north"] == "0"}
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(["field", "frame", "mjd_utc", "psf_stars", "sigma_px", "sn_est",
                    "ra_deg", "dec_deg", "east_residual_as", "north_residual_as"])
    for name in sorted(peaks):
        analyze([r for r in rows if r["field"] == name], peaks[name], table)
    path = ROOT / "centroids.csv"
    if "--check" in sys.argv:
        if path.read_text() != out.getvalue():
            raise SystemExit("Centroids changed")
    else:
        path.write_text(out.getvalue())


if __name__ == "__main__":
    main()
