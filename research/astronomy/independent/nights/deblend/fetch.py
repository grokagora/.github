"""Verify C024's off-date DECam detectors and wide PS1 comparison fields."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from astropy.io import fits
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
CACHE = HERE / ".raw"
sys.path.append(str(HERE.parent))
import references

API = "https://astroarchive.noirlab.edu/api"
BANDS = {"2024-07-14": "r", "2024-07-16": "r", "2025-09-30": "i", "2025-10-27": "gri"}
FIELDS = ("date archive_file expnum proposal band seconds mjd_mid extension detector ccdnum "
          "fwhm_px edge_arcsec md5sum subset_sha256").split()


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def inventory(products, detectors):
    chosen = {}
    for item in sorted(products, key=lambda x: (not x["archive_filename"].endswith("_v1.fits.fz"),
                                                x["archive_filename"])):
        if item["release_date"] <= "2026-12-15":
            chosen.setdefault(item["EXPNUM"], item)
    files = {item["archive_filename"]: item for item in chosen.values()}
    centers = {}
    for p in read(HERE.parent / "predictions.csv"):
        centers.setdefault(p["utc_mid"][:10], np.array([p["ra_deg"], p["dec_deg"]], float))
    for ccd in detectors:
        item = files.get(ccd["archive_filename"])
        if not item:
            continue
        band = item["ifilter"].split()[0]
        corners = [ccd[f"hdu:COR{i}{axis}1"] for i in range(1, 5) for axis in ["RA", "DEC"]]
        if not all(corners):
            continue
        xy = np.array(corners, float).reshape(4, 2)
        for date, bands in BANDS.items():
            pos = centers[date]
            if band not in bands or np.max(np.abs(xy.mean(axis=0) - pos)) > 0.4:
                continue
            hull = ConvexHull((xy - pos) * [3600 * np.cos(np.radians(pos[1])), 3600])
            edge = -max(hull.equations[:, 2])
            if edge < 20:
                continue
            mid = item["MJD-OBS"] + item["exposure"] / 172800
            yield dict(zip(FIELDS[:-1], map(str, [
                date, Path(item["archive_filename"]).name, item["EXPNUM"], item["proposal"],
                band, item["exposure"], f"{mid:.11f}", ccd["hdu:hdu_idx"] + 1,
                ccd["hdu:EXTNAME"], ccd["hdu:CCDNUM"], ccd["hdu:FWHM"], f"{edge:.2f}",
                item["md5sum"]]), strict=True))


def query(hdu=False):
    fields = ["archive_filename", "md5sum", "EXPNUM", "ifilter", "MJD-OBS", "exposure",
              "proposal", "release_date", "ra_center", "dec_center"]
    if hdu:
        columns = ["hdu_idx", "CCDNUM", "EXTNAME", "FWHM", "AVSIG"]
        columns += [f"COR{i}{axis}1" for i in range(1, 5) for axis in ["RA", "DEC"]]
        fields = ["archive_filename"] + ["hdu:" + c for c in columns]
    search = [["instrument", "decam"], ["proc_type", "instcal"], ["prod_type", "image"],
              ["ra_center", 52.5, 57.6], ["dec_center", 13.75, 16.75], ["exposure", 20, 1800]]
    url = f"{API}/adv_search/find/?limit=20000" + ("&rectype=hdu" if hdu else "")
    result = json.loads(subprocess.check_output([
        "curl", "-fsSL", "--max-time", "180", "--retry", "2", url,
        "-H", "Content-Type: application/json", "--data", json.dumps(dict(outfields=fields, search=search))
    ]))
    if not isinstance(result, list) or not 1 < len(result) < 20000:
        raise ValueError("Incomplete DECam inventory")
    return result[1:]


ORIGINAL = {(x["expnum"], x["ccdnum"]) for x in read(HERE.parent / "archive.csv")}


def image_path(row):
    if (row["expnum"], row["ccdnum"]) in ORIGINAL:
        return HERE.parent / ".raw" / (row["expnum"] + ".fits")
    return CACHE / f"{row['expnum']}-{row['detector']}.fits"


def verify(row, path):
    with fits.open(path) as hdus:
        h = hdus[0].header
        ccd = hdus[1]
        mid = h["MJD-OBS"] + h["EXPTIME"] / 172800
        if (str(h["EXPNUM"]) != row["expnum"] or h["PROPID"] != row["proposal"]
                or str(ccd.header["CCDNUM"]) != row["ccdnum"] or ccd.name != row["detector"]
                or h["FILTER"].split()[0] != row["band"] or h["EXPTIME"] != float(row["seconds"])
                or abs(mid - float(row["mjd_mid"])) * 86400 > 0.1):
            raise ValueError(f"Incorrect metadata for {path.name}")
        info = ccd.fileinfo()
        if path.stat().st_size != info["datLoc"] + info["datSpan"] or len(ccd.shape) != 2:
            raise ValueError(f"Incomplete detector for {path.name}")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if row.get("subset_sha256", digest) != digest:
        raise ValueError(f"Changed bytes for {path.name}")
    return digest


def obtain(row, fetch):
    path = image_path(row)
    if path.exists() or not fetch or path.parent != CACHE:
        return verify(row, path)
    url = f"{API}/retrieve/{row['md5sum']}/?hdus=0,{row['extension']}"
    part = path.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--max-time", "180", "--retry", "2",
                    "-o", str(part), url], check=True)
    digest = verify(row, part)
    part.replace(path)
    print(path.name, flush=True)
    return digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--metadata", action="store_true")
    args = parser.parse_args()
    rows = read(HERE / "detectors.csv")
    if args.metadata:
        saved = [{k: row[k] for k in FIELDS[:-1]} for row in rows]
        live = sorted(inventory(query(), query(True)), key=lambda r: (r["date"], r["mjd_mid"]))
        if live != saved:
            raise ValueError("NOIRLab metadata changed")
    if args.fetch:
        CACHE.mkdir(parents=True, exist_ok=True)
    visited = set()
    for row in rows:
        path = image_path(row)
        if path not in visited:
            obtain(row, args.fetch)
            visited.add(path)
    stacks = read(HERE / "references.csv")
    for row in stacks:
        references.cutout(row, args.fetch, CACHE, 2048)
    print(f"Verified {len(visited)} DECam detectors and {len(stacks)} PS1 stacks")


if __name__ == "__main__":
    main()
