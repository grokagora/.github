"""Measure peaks and the same sky positions at other dates in calibrated DECam images."""

import argparse
import csv
import io
import subprocess
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
SERVICE = "https://datalab.noirlab.edu/svc/cutout"
# Positions are approximate centers for remeasurement after inspecting the fields.
FIELDS = [
    ("C024", "35.931775,10.356367", 0.1, [
        ("151128_022733", "z", 57, 497114, 35.91750, 10.35219),
        ("151128_025106", "z", 3, 497124, 35.91719, 10.35210),
    ]),
    ("C024", "35.9171,10.3521", 0.04, [
        ("180904_090339", "z", 60, 768872, 35.91735, 10.35214),
        ("180904_090537", "z", 7, 768873, 35.91735, 10.35214),
    ]),
    ("C024", "39.228868,11.481773", 0.08, [
        ("160724_100845", "z", 20, 554309, 39.22630, 11.48158),
        ("181016_024908", "z", 20, 783868, 39.22630, 11.48158),
        ("181105_054305", "z", 20, 790950, 39.22630, 11.48158),
    ]),
    ("C224", "133.187325,20.314014", 0.02, [
        ("141229_071554", "r", 18, 392838, 133.187325, 20.314014),
        ("141229_072038", "g", 18, 392841, 133.187279, 20.314029),
        ("160113_062040", "r", 16, 510908, 133.187325, 20.314014),
        ("160113_062312", "g", 16, 510909, 133.187279, 20.314029),
    ]),
]


def read(name, hdu, center, size, cache):
    path = cache / name if cache else None
    if path and path.exists():
        return fits.getdata(path, header=True)
    url = f"{SERVICE}?col=&siaRef={name}.fz&extn={hdu}&POS={center}&SIZE={size},{size}"
    data = subprocess.check_output(["curl", "-fsSL", "--max-time", "120", "--retry", "2", url])
    image, header = fits.getdata(io.BytesIO(data), header=True)
    if path:
        path.write_bytes(data)
    return image, header


def peaks(image, header, ra, dec):
    wcs = WCS(header)
    width = header["FWHM"] / 2.35482
    filtered = gaussian_filter(image.astype(float), width)
    sky = np.nanmedian(filtered)
    scatter = 1.4826 * np.nanmedian(abs(filtered - sky))
    y, x = np.indices((13, 13)) - 6
    for east in range(-24, 25, 4):
        for north in range(-24, 25, 4):
            cx, cy = wcs.world_to_pixel_values(ra + east / (3600 * np.cos(np.radians(dec))),
                                               dec + north / 3600)
            i, j = x + int(round(float(cx))), y + int(round(float(cy)))
            if min(i.min(), j.min()) < 0 or i.max() >= image.shape[1] or j.max() >= image.shape[0]:
                continue
            inside = np.hypot(i - cx, j - cy) < 4
            score = np.where(inside, (filtered[j, i] - sky) / scatter, -np.inf)
            if np.isnan(score).any():
                continue
            pos = np.unravel_index(score.argmax(), score.shape)
            peak = score[pos]
            point = ["", ""]
            if (east, north) == (0, 0) and peak >= 4:
                px, py = i[pos], j[pos]
                data = image[y + py, x + px].astype(float)

                def residual(p):
                    dx, dy, height, base = p
                    g = np.exp(-((x - dx)**2 + (y - dy)**2) / (2 * width**2))
                    return (base + height * g - data).ravel()

                fit = least_squares(residual, [0, 0, np.ptp(data), np.median(data)])
                if not fit.success or np.linalg.norm(fit.x[:2]) > 3 or fit.x[2] <= 0:
                    raise ValueError(f"Unstable peak in {header['EXPNUM']}")
                point = [f"{v:.9f}" for v in wcs.pixel_to_world_values(px + fit.x[0], py + fit.x[1])]
            yield [east, north, f"{peak:.3f}", *point]


def reduce(cache):
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow("target exposure band mjd east north peak ra dec".split())
    for target, center, size, frames in FIELDS:
        for stamp, band, hdu, exp, ra, dec in frames:
            name = f"c4d_{stamp}_ooi_{band}_v1.fits"
            image, header = read(name, hdu, center, size, cache)
            if header["EXPNUM"] != exp or not header["FILTER"].startswith(band):
                raise ValueError(f"Unexpected exposure for {stamp}")
            mjd = header["MJD-OBS"] + header["EXPTIME"] / 172800
            for row in peaks(image, header, ra, dec):
                table.writerow([target, exp, band, f"{mjd:.8f}", *row])
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = reduce(args.cache)
    path = HERE / "peaks.csv"
    if args.write:
        path.write_text(result, newline="")
    elif path.read_text() != result:
        raise SystemExit("Peak table mismatch")
