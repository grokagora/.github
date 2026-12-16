"""Secondary, post-test checks on TESS event locations and timing."""

import csv
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from measure import RADIUS, RAW, X, Y, measure, predictions, sectors, stamp
from model import trapezoid


def profiles(data, events):
    for sector, center, _, _ in events:
        t, _, flux = data[sector]
        hours = (t - center) * 24
        baseline = (abs(hours) >= 2.64) & (abs(hours) <= 5.76)
        local = abs(hours) <= 4
        yield sector, hours[local], np.median(flux[baseline]) - flux[local]


def center(row, sector, image):
    with ZipFile(RAW / f"{row['tic']}-{sector}.zip") as archive:
        name, = [name for name in archive.namelist() if name.endswith(".fits")]
        data = archive.read(name)
    with fits.open(BytesIO(data), memmap=False) as hdus:
        plate = WCS(hdus[2].header, naxis=2)
    ra, dec = float(row["ra_deg"]), float(row["dec_deg"])
    cx, cy = plate.world_to_pixel_values(ra, dec)
    # A positive core centroid provides a separate check on the peak pixel.
    core = np.where(RADIUS <= 1, image.clip(min=0), 0)
    if core.sum() <= 0:
        return np.nan, np.nan
    x, y = (core * X).sum() / core.sum(), (core * Y).sum() / core.sum()
    return x + 5 - cx, y + 5 - cy


def offset(t, flux):
    def residual(p):
        shift, amp, width, flat, level = p
        return flux - level - amp * trapezoid(t - shift, width, flat)
    amp = np.median(flux[abs(t) < .6])
    opt = least_squares(residual, [0, max(amp, 1), 1.5, .2, 0],
                        bounds=([-.75, 0, .7, 0, -np.inf], [.75, np.inf, 2.4, .69, np.inf]),
                        loss="soft_l1", f_scale=3.)
    if not opt.success:
        raise ValueError("Timing fit failed")
    return opt.x[0]


def details(row, data, kind):
    result, sample, _, _ = measure(row, data, kind)
    folds = list(profiles(data, sample))
    sectors_used = sorted({s for s, _, _ in folds})
    centers = []
    timing = []
    for s in sectors_used:
        img = np.median([r[3] for r in sample if r[0] == s], axis=0)
        centers.append(center(row, s, img))
        leave = [v for v in folds if v[0] != s]
        timing.append(offset(*[np.concatenate([v[k] for v in leave]) for k in (1, 2)]))
    shift = offset(*[np.concatenate([v[k] for v in folds]) for k in (1, 2)])
    x, y = np.nanmedian(centers, axis=0)
    return [*result[:2], *(f"{v:.3f}" for v in (x, y, 60 * shift, 60 * min(timing), 60 * max(timing)))]


if __name__ == "__main__":
    table = csv.writer(sys.stdout, lineterminator="\n")
    table.writerow("tic type median_dx_px median_dy_px shift_min omit_low_min omit_high_min".split())
    for star in predictions():
        data = {s: stamp(star, s) for s in sectors(star)}
        for kind in ("primary", "secondary"):
            table.writerow(details(star, data, kind))
