"""Measure the preregistered C024 pair and every translated control."""

import argparse
import csv
import hashlib
import io
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from astropy import units as u
from astropy.io import fits
from astropy.nddata import Cutout2D
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
SERVICE = "https://astroarchive.noirlab.edu/api/retrieve"
FILES = {
    "953779": "4848c60f160127754c64357e86e4e244",
    "954075": "c045956183dd49a28274813bfccbc5fd",
}
CENTER = (45.575746, 12.933980)
HEADER = ("east north score_a score_b ra_a dec_a ra_b dec_b veto_a veto_b "
          "motion_error outcome").split()


def read(row, cache):
    digest = FILES[row["expnum"]]
    path = cache / f"{digest}.selected"
    if not path.exists():
        # Request both adjacent HDUs and check the returned CCD number explicitly.
        ext = int(row["extension"])
        subprocess.run(["curl", "-fsSL", "--max-time", "3000", "--retry", "1",
                        f"{SERVICE}/{digest}/?hdus=0,{ext-1},{ext}", "-o", str(path)], check=True)
    with fits.open(path) as hdus:
        h = hdus[0].header
        ccd = hdus[2]
        mid = h["MJD-OBS"] + h["EXPTIME"] / 172800
        if (str(h["EXPNUM"]) != row["expnum"] or str(ccd.header["CCDNUM"]) != row["ccdnum"]
                or h["FILTER"].split()[0] != row["band"] or h["EXPTIME"] != float(row["seconds"])
                or abs(mid - float(row["mjd_mid"])) * 86400 > 1):
            raise ValueError(f"Unexpected image for {row['archive_file']}")
        wcs = WCS(ccd.header)
        pixel = wcs.world_to_pixel_values(*CENTER)
        cutout = Cutout2D(ccd.data, pixel, 0.08 * u.deg, wcs=wcs, mode="strict")
        print(row["expnum"], cutout.data.shape, hashlib.sha256(cutout.data.tobytes()).hexdigest())
        return Frame(cutout.data.astype(float), cutout.wcs, ccd.header["FWHM"])


def scale(dec):
    return 3600 * np.array([np.cos(np.radians(dec)), 1.0])


class Frame:
    def __init__(self, image, wcs, fwhm):
        self.image = image
        self.wcs = wcs
        self.width = fwhm / 2.355
        smooth = gaussian_filter(image, self.width)
        delta = smooth - np.nanmedian(smooth)
        self.score = delta / (1.4826 * np.nanmedian(abs(delta)))

    def peak(self, center, radius):
        x, y = np.round(self.wcs.world_to_pixel_values(*center)).astype(int)
        # 0.263 arcsec/pixel with room for optical distortion.
        pad = int(np.ceil(radius / 0.23)) + 1
        h, w = self.image.shape
        if min(x, y, w-1-x, h-1-y) < pad:
            return np.nan, None
        j, i = np.mgrid[y-pad:y+pad+1, x-pad:x+pad+1]
        sky = np.stack(self.wcs.pixel_to_world_values(i, j), axis=-1)
        inside = np.linalg.norm((sky-center) * scale(center[1]), axis=-1) <= radius
        values = np.where(inside, self.score[j, i], -np.inf)
        idx = np.unravel_index(values.argmax(), values.shape)
        return values[idx], (i[idx], j[idx])

    def centroid(self, pixel):
        px, py = pixel
        y, x = np.indices((13, 13)) - 6
        data = self.image[y + py, x + px]
        if not np.isfinite(data).all():
            return None

        def residual(p):
            dx, dy, amplitude, sky = p
            g = np.exp(-((x-dx)**2 + (y-dy)**2) / (2 * self.width**2))
            return (sky + amplitude * g - data).ravel()

        fit = least_squares(residual, [0, 0, np.ptp(data), np.median(data)],
                            bounds=([-np.inf, -np.inf, 0, -np.inf], np.inf))
        if not fit.success or np.linalg.norm(fit.x[:2]) > 3 or fit.x[2] <= 0:
            return None
        return np.array(self.wcs.pixel_to_world_values(*(pixel + fit.x[:2])))


def trial(frames, centers, shift):
    points = [p + shift / scale(p[1]) for p in centers]
    scores, peaks = zip(*(f.peak(p, 3) for f, p in zip(frames, points)))
    result = [*shift, *scores] + [None] * 7
    if not np.isfinite(scores).all():
        return [*result, "missing"]
    if min(scores) < 5:
        return [*result, "weak"]
    centroids = [f.centroid(px) for f, px in zip(frames, peaks)]
    if any(v is None for v in centroids):
        return [*result, "unstable"]
    result[4:8] = np.ravel(centroids)
    errors = [(v-p) * scale(p[1]) for v, p in zip(centroids, points)]
    result[10] = np.linalg.norm(errors[1] - errors[0])
    result[8:10] = [f.peak(p, 1)[0] for f, p in zip(frames[::-1], centroids)]
    if not np.isfinite(result[8:10]).all():
        return [*result, "missing"]
    if max(np.linalg.norm(errors, axis=1)) > 3:
        return [*result, "radius"]
    if result[10] > 0.8:
        return [*result, "motion"]
    return [*result, "fixed" if max(result[8:10]) >= 4 else "pass"]


def measure(cache):
    with (HERE / "primary.csv").open() as f:
        rows = list(csv.DictReader(f))
    cache.mkdir(parents=True, exist_ok=True)
    frames = [read(row, cache) for row in rows]
    centers = [np.array([r["ra_deg"], r["dec_deg"]], float) for r in rows]
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEADER)
    for east in range(-64, 65, 8):
        for north in range(-64, 65, 8):
            row = trial(frames, centers, np.array([east, north]))
            values = [f"{v:.9f}" if isinstance(v, float) else v for v in row]
            if (east, north) == (0, 0):
                print("Target", *values[2:])
            writer.writerow(values)
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    saved = HERE / "trials.csv"
    if args.cache:
        output = measure(args.cache)
    else:
        with tempfile.TemporaryDirectory(dir=HERE) as directory:
            output = measure(Path(directory))
    if args.check:
        if output != saved.read_text():
            raise SystemExit("Measurements differ from snapshot")
    else:
        saved.write_text(output)
