"""Determine independent ESA image geometry from NEOCC text headers only."""

import csv
import io
import re
import sys
import warnings

import numpy as np
from astropy.time import Time
from astropy.wcs import WCS, FITSFixedWarning

from ephem import ROOT, RAW, forecast, model

SITES = {"033": (11.71124, 0.630904, 0.773338), "J04": (343.48818, 0.881471, 0.471466)}


def read_header(name):
    fields = {}
    for line in (RAW / f"{name}.hdr").read_text().splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        fields[key.strip()] = value.split("/")[0].strip().strip("'").strip()
    return fields


def midpoint(header):
    utc = header["DATE-OBS"]
    if "T" not in utc:
        utc += "T" + header["TIME-OBS"]
    return Time(utc, format="isot", scale="utc").mjd + float(header["EXPTIME"]) / 172800


def geometry(h, pos):
    nx, ny = int(h["NAXIS1"]), int(h["NAXIS2"])
    if "CRVAL1" in h:
        keys = r"CRVAL[12]|CRPIX[12]|CD[12]_[12]|PV[12]_[0-9]+"
        wcs = {k: float(v) for k, v in h.items() if re.fullmatch(keys, k)}
        wcs.update(CTYPE1="RA---TPV", CTYPE2="DEC--TPV")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", FITSFixedWarning)
            x, y = WCS(wcs).all_world2pix(*pos, 1)
        return "TPV", f"{x:.2f}", f"{y:.2f}", min(x-1, nx-x, y-1, ny-y)
    center = np.array([h["RA"], h["DEC"]], float)
    diff = (pos - center) * [np.cos(np.radians(pos[1])), 1.0] * 3600
    return "nominal", "", "", min(nx, ny) / 2 - np.linalg.norm(diff) / float(h["SCALE"])


def predictions():
    with (RAW / "ssos.tsv").open() as stream:
        images = [r for r in csv.DictReader(stream, delimiter="\t")
                  if r["Telescope/Instrument"].startswith("ESA-")]
    frames = [(r["Image"], read_header(r["Image"]), float(r["MJD"])) for r in images]
    frames = [(n, h, mjd) for n, h, mjd in frames if h]
    sites = [n[:3] for n, _, _ in frames]
    dates = [midpoint(h) for _, h, _ in frames]
    solution = forecast.solution()
    solution[0].SITES.update(SITES)
    sky, cov = model.predict(solution, sites, dates, True)
    stream = io.StringIO()
    table = csv.writer(stream, lineterminator="\n")
    table.writerow("image mjd_mid utc_mid seconds ra_deg dec_deg minor_as major_as radius_as geometry x y margin_px".split())
    for (n, h, mjd), t, pos, matrix in zip(frames, dates, sky, cov, strict=True):
        if abs(mjd-t) * 86400 > 1:
            raise ValueError(f"Time mismatch for {n}")
        low, high = np.sqrt(np.linalg.eigvalsh(matrix))
        mode, x, y, margin = geometry(h, pos)
        radius = 3.0 if n.startswith("J04") else 4.0
        table.writerow([n, f"{t:.9f}", Time(t, format="mjd").isot, h["EXPTIME"],
                        *[f"{a:.9f}" for a in pos], f"{low:.4f}", f"{high:.4f}", radius,
                        mode, x, y, f"{margin:.2f}"])
    return stream.getvalue()


if __name__ == "__main__":
    table = predictions()
    if "--check" in sys.argv and table != (ROOT / "predictions.csv").read_text():
        raise SystemExit("Predictions changed")
    print(table, end="")
