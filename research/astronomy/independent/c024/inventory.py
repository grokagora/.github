"""Reproduce the metadata-only DECam search and calculate C024 forecasts."""

import argparse
import csv
import io
import json
import subprocess
from collections import defaultdict
from pathlib import Path

import numpy as np
from astropy.time import Time
from scipy.interpolate import CubicSpline
from scipy.spatial import ConvexHull

from track import HERE, predict

API = "https://astroarchive.noirlab.edu/api/adv_search/find/"
BASE = [["instrument", "decam"], ["proc_type", "instcal"], ["prod_type", "image"]]
STRIPS = [(52, 12, 18), (44, 10, 17), (36, 8, 15), (28, 7, 13)]
# The second pass covers the unused dates retained from the archive snapshot.
BOXES = [
    (45.55, 13.2, 953779, 954075), (42.5, 12.3, 763831, 790955),
    (50.4, 14.1, 1135809, 1139903), (52., 14.5, 1236520, 1254666),
    (54., 15., 1310771, 1312771), (52.2, 14.6, 1367765, 1368705),
    (56., 15.4, 1421629, 1429605),
]
USED = {"2015-11-28", "2016-07-24", "2017-10-24", "2017-10-25",
        "2018-11-10", "2018-11-12", "2018-11-13", "2018-11-14"}
COLUMNS = ("expnum archive_file seconds band utc_mid mjd_mid ra_deg dec_deg minor_arcsec "
           "major_arcsec sep_deg hdu_idx ccdnum detector fwhm_px edge_arcsec status").split()


def query(fields, filters, hdu=False):
    endpoint = API + ("?limit=10000&rectype=hdu" if hdu else "?limit=20000")
    payload = {"outfields": fields, "search": BASE + filters}
    raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "180", "--retry", "2",
                                   endpoint, "-H", "Content-Type: application/json",
                                   "--data", json.dumps(payload)])
    response = json.loads(raw)
    if not isinstance(response, list) or len(response) > (10000 if hdu else 20000):
        raise ValueError(f"Incomplete or invalid archive response for {filters}")
    return response[1:]


def search():
    fields = ["archive_filename", "ra_center", "dec_center", "EXPNUM",
              "exposure", "ifilter", "MJD-OBS", "release_date"]
    for low, south, north in STRIPS:
        filters = [["ra_center", low, low + 8], ["dec_center", south, north],
                   ["exposure", 30, 1800]]
        for r in query(fields, filters):
            if r["release_date"] <= "2026-12-15" and r["MJD-OBS"]:
                yield (r["EXPNUM"], Path(r["archive_filename"]).name, r["MJD-OBS"],
                       r["exposure"], r["ifilter"].split()[0], r["ra_center"], r["dec_center"])


def detectors():
    columns = ["hdu_idx", "CCDNUM", "EXTNAME", "FWHM", "AVSIG"]
    columns += [f"COR{i}{axis}1" for i in range(1, 5) for axis in ["RA", "DEC"]]
    fields = ["archive_filename", "EXPNUM"] + [f"hdu:{k}" for k in columns]
    for ra, dec, lo, hi in BOXES:
        filters = [["ra_center", ra-1.6, ra+1.6], ["dec_center", dec-1.6, dec+1.6],
                   ["EXPNUM", lo, hi]]
        for row in query(fields, filters, hdu=True):
            yield [Path(row["archive_filename"]).name, row["EXPNUM"]] + [
                row["hdu:"+k] for k in columns]


def nearest(fields, name, xy):
    options = []
    for row in fields[name]:
        if not all(row[7:]):
            continue
        points = np.array(row[7:], float).reshape(4, 2) - xy
        points[:, 0] *= np.cos(np.radians(xy[1]))
        hull = ConvexHull(points * 3600)
        options.append((-max(hull.equations[:, 2]), row))
    if not options:
        raise ValueError(f"No valid CCD metadata for {name}")
    return max(options)


def coverage(data, fields):
    data.sort(key=lambda r: (not r[1].endswith("_v1.fits.fz"), r[1]))
    t = np.array([float(r[2]) + float(r[3]) / 172800 for r in data])
    grid = np.arange(t.min()-5, t.max()+10, 5.)
    sky = CubicSpline(grid, predict(grid))(t)
    delta = sky - np.array([r[5:] for r in data], float)
    delta[:, 0] *= np.cos(np.radians(sky[:, 1]))
    sep = np.linalg.norm(delta, axis=1)
    keep = sep < 1.3
    pos, err = predict(t[keep], True)
    unique = {}
    for r, mid, xy, axes, dist in zip(np.array(data)[keep], t[keep], pos, err, sep[keep]):
        exp, filename, _, seconds, band = r[:5]
        if exp in unique:
            continue
        utc = Time(mid, format="mjd").isot
        entry = [exp, filename, seconds, band, utc, f"{mid:.11f}",
                 *(f"{v:.9f}" for v in xy), *(f"{a:.6f}" for a in axes), f"{dist:.5f}"]
        if utc[:10] in USED:
            extra = [""] * 5 + ["used_or_listed"]
        else:
            edge, ccd = nearest(fields, filename, xy)
            extra = [*ccd[2:6], f"{edge:.2f}", "inside" if edge >= 0 else "outside"]
        unique[exp] = entry + extra
    print(len(data), "products,", len({r[0] for r in data}), "exposures,",
          int(keep.sum()), "nearby products,", len(unique), "nearby exposures")
    return sorted(unique.values(), key=lambda row: row[4])


def render(data, hdus):
    fields = defaultdict(list)
    for row in hdus:
        fields[row[0]].append(row)
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(coverage(data, fields))
    return buffer.getvalue()


def check():
    with (HERE / "coverage.csv").open() as f:
        rows = list(csv.DictReader(f))
    valid = [r for r in rows if r["status"] == "inside"]
    deepest = sorted(valid, key=lambda r: -float(r["seconds"]))[:2]
    with (HERE / "primary.csv").open() as f:
        primary = list(csv.DictReader(f))
    if [r["expnum"] for r in deepest[::-1]] != [r["expnum"] for r in primary]:
        raise ValueError("Selection differs from the two longest integrations")
    mid = [float(r["mjd_mid"]) for r in rows]
    pos, err = predict(mid, True)
    for row, xy, axes in zip(rows, pos, err):
        expected = np.array([row[k] for k in ["ra_deg", "dec_deg", "minor_arcsec", "major_arcsec"]], float)
        gaps = np.abs(np.r_[xy, axes] - expected) * [3600, 3600, 1, 1]
        if max(gaps) > 0.001:
            raise ValueError(f"Prediction mismatch for {row['expnum']}")
    for locked, row in zip(primary, deepest[::-1]):
        if int(row["hdu_idx"]) + 1 != int(locked["extension"]):
            raise ValueError("Incorrect FITS extension")
        for key in ["ra_deg", "dec_deg", "minor_arcsec", "major_arcsec", "seconds", "mjd_mid"]:
            if abs(float(locked[key]) - float(row[key])) > 1e-8:
                raise ValueError(f"Changed forecast field {key}")
    print(len(valid), "on a detector across", len({r["utc_mid"][:10] for r in valid}), "unlisted nights")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true", help="repeat live metadata queries")
    args = parser.parse_args()
    if args.archive:
        result = render(list(search()), detectors())
        if result != (HERE / "coverage.csv").read_text():
            raise SystemExit("Live inventory differs from the snapshot")
    check()
