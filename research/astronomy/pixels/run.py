"""Measure peaks in DECam cutouts at three candidate catalog detections."""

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

ROOT = Path(__file__).parent
SERVICE = "https://datalab.noirlab.edu/svc/cutout"
# Archive extensions need not have the same number as the DECam detector.
FRAMES = [
    ("c4d.553898.41.153", 40, "35.359671,15.574706"),
    ("c4d.690572.37.416", 37, "36.414626,15.805006"),
    ("c4d.690578.32.954", 32, "36.414626,15.805006"),
]


def cutout(row, extension, center, cache):
    name = row["exposure"].removesuffix("ls9") + "v1.fits.fz"
    url = f"{SERVICE}?col=&siaRef={name}&extn={extension}&POS={center}&SIZE=0.01,0.01"
    path = cache / name if cache else None
    if path and path.exists():
        data = path.read_bytes()
    else:
        data = subprocess.check_output(["curl", "-fsSL", "--max-time", "90", "--retry", "2", url])
    image, header = fits.getdata(io.BytesIO(data), header=True)
    _, exp, ccd, _ = row["measid"].split(".")
    if (header["EXPNUM"], header["CCDNUM"]) != (int(exp), int(ccd)) or min(image.shape) < 100:
        raise ValueError(f"Incorrect detector or coverage for {name}")
    if path and not path.exists():
        path.write_bytes(data)
    return image.astype(float), header


def measure(image, width, x0, y0):
    y, x = np.indices(image.shape)
    aperture = (x - x0)**2 + (y - y0)**2 <= 6**2
    i, j, pixels = x[aperture], y[aperture], image[aperture]

    def error(params):
        cx, cy, height, sky = params
        return sky + height * np.exp(-((i - cx)**2 + (j - cy)**2) / (2 * width**2)) - pixels

    fit = least_squares(error, [x0, y0, np.ptp(pixels), np.median(pixels)])
    cx, cy, height, _ = fit.x
    if not fit.success or height <= 0 or np.hypot(cx - x0, cy - y0) > 3:
        raise ValueError("Unstable local peak")
    return cx, cy


def offset(point, ref):
    east = (point[0] - ref[0]) * np.cos(np.deg2rad(ref[1]))
    return 3600 * np.array([east, point[1] - ref[1]])


def analyze(cache):
    with (ROOT.parent / "c023/catalog.csv").open(newline="") as stream:
        catalog = {row["measid"]: row for row in csv.DictReader(stream)}
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(["exposure", "ccd", "mjd_mid", "peak_ra", "peak_dec", "catalog_offset_arcsec",
                    "smoothed_peak_over_mad", "ref_ra", "ref_dec"])
    locations = []
    references = []
    for key, extension, center in FRAMES:
        row = catalog[key]
        image, header = cutout(row, extension, center, cache)
        plate = WCS(header)
        width = header["FWHM"] / 2.35482
        blurred = gaussian_filter(image, width)
        sky = np.median(blurred)
        scatter = 1.4826 * np.median(np.abs(blurred - sky))
        y, x = np.indices(image.shape)
        radius = np.hypot(x - image.shape[1] // 2, y - image.shape[0] // 2)
        cy, cx = np.unravel_index(np.where(radius < 15, blurred, -np.inf).argmax(), image.shape)
        target = plate.pixel_to_world_values(*measure(image, width, cx, cy))
        locations.append(target)
        separation = np.linalg.norm(offset(target, (float(row["ra"]), float(row["dec"]))))
        score = (blurred[cy, cx] - sky) / scatter
        ref = ["", ""]
        if header["FILTER"].startswith("r"):
            region = (radius >= 20) & (radius < 45)
            ry, rx = np.unravel_index(np.where(region, blurred, -np.inf).argmax(), image.shape)
            star = plate.pixel_to_world_values(*measure(image, width, rx, ry))
            references.append(star)
            ref = [f"{v:.8f}" for v in star]
        mjd = header["MJD-OBS"] + header["EXPTIME"] / 172800
        table.writerow([header["EXPNUM"], header["CCDNUM"], f"{mjd:.6f}",
                        *(f"{v:.8f}" for v in target), f"{separation:.3f}", f"{score:.2f}", *ref])
    motion = offset(locations[2], locations[1])
    drift = offset(references[1], references[0])
    for label, delta in [("Source", motion), ("Neighbor", drift), ("Relative", motion - drift)]:
        print(f"{label} displacement {np.linalg.norm(delta):.3f} arcsec, "
              f"east {delta[0]:+.3f}, north {delta[1]:+.3f}")
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="existing local directory to reuse FITS cutouts")
    parser.add_argument("--write", action="store_true", help="replace peaks.csv")
    args = parser.parse_args()
    measured = analyze(args.cache)
    target = ROOT / "peaks.csv"
    if args.write:
        target.write_text(measured, encoding="utf-8")
    elif target.read_text(encoding="utf-8") != measured:
        raise SystemExit("Measurements differ from peaks.csv")
