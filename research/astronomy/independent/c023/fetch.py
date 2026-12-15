"""Retrieve only the DECam cutouts for the selected dates after locking the forecast."""

import argparse
import csv
import subprocess
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import FITSFixedWarning, WCS
from astropy.wcs.utils import proj_plane_pixel_scales

ROOT = Path(__file__).resolve().parent
SERVICE = "https://datalab.noirlab.edu/svc/cutout"
PRIMARY = "230917"
TRANSFER = ("251027_052831", "251027_053029")
EXTRA = ("190103_020338", "230830_075830", "250930_080951")


def rows():
    with (ROOT / "exposures.csv").open(newline="") as stream:
        images = list(csv.DictReader(stream))
    with (ROOT / "predictions.csv").open(newline="") as stream:
        for record, prediction in zip(images, csv.DictReader(stream), strict=True):
            if not record["name"].startswith(prediction["frame"]):
                raise ValueError("Frame mismatch")
            yield {**record, **prediction}


def crop(path, row, size):
    with fits.open(path) as hdus:
        header = hdus[0].header.copy()
        header.extend(hdus[1].header, update=True)
        data = hdus[1].data
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        plate = WCS(header, naxis=2)
    center = np.array(plate.world_to_pixel_values(float(row["ra"]), float(row["dec"])))
    half = 0.5 * size / proj_plane_pixel_scales(plate)
    start = np.maximum(0, np.floor(center - half)).astype(int)
    end = np.minimum(data.shape[::-1], np.ceil(center + half)).astype(int)
    if np.any(end <= start):
        raise ValueError(f"Wrong detector for {row['frame']}")
    x, y = start
    header["CRPIX1"] -= x
    header["CRPIX2"] -= y
    image = fits.PrimaryHDU(data[y:end[1], x:end[0]], header)
    image.writeto(path, overwrite=True, output_verify="silentfix")


def fetch(row):
    name = row["name"]
    dest = ROOT / ".cutouts" / name
    if dest.exists():
        return
    size = 0.034 if PRIMARY in name else 0.05
    ext = int(row["hdu_idx"]) + 1
    url = (f"{SERVICE}?col=&siaRef={name}&extn={ext}&POS={row['ra']},{row['dec']}"
           f"&SIZE={size},{size}")
    subset = PRIMARY not in name and "190103" not in name
    if subset:
        selection = str(ext) if row["frame"][4:] in TRANSFER else f"0,{ext}"
        url = f"https://astroarchive.noirlab.edu/api/retrieve/{row['md5']}/?hdus={selection}"
    tmp = dest.with_suffix(".part")
    command = ["curl", "-fsSL", "--max-time", "150", "--retry", "2", url, "-o", str(tmp)]
    try:
        subprocess.run(command, check=True)
        if subset:
            crop(tmp, row, size)
        header = fits.getheader(tmp)
        if header["CCDNUM"] != ext:
            raise ValueError(f"Unexpected detector in {name}")
        mid = header["MJD-OBS"] + header["EXPTIME"] / 172800
        print(name, header["CCDNUM"], header["NAXIS1"], header["NAXIS2"],
              f"{(mid-float(row['mjd_mid']))*86400:.3f}s", flush=True)
        tmp.rename(dest)
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("first", "primary", "transfer", "extra"))
    args = parser.parse_args()
    (ROOT / ".cutouts").mkdir(exist_ok=True)
    dates = {"first": ("230917_083846",), "primary": (PRIMARY,), "transfer": TRANSFER, "extra": EXTRA}
    selected = [r for r in rows() if r["frame"][4:].startswith(dates[args.stage])]
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(fetch, selected))
