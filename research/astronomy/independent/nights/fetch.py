"""Look up DECam files and verify one calibrated CCD per withheld exposure."""

import argparse
import csv
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from astropy.io import fits

HERE = Path(__file__).resolve().parent
API = "https://astroarchive.noirlab.edu/api"
MANIFEST = HERE / "archive.csv"
FIELDS = ["expnum", "archive_file", "proposal", "band", "seconds", "mjd_mid",
          "detector", "ccdnum", "extension", "md5sum", "archive_bytes",
          "subset_bytes", "subset_sha256"]
PRIMARY = {"953779", "954075"}


def selected():
    with (HERE.parent / "c024/coverage.csv").open() as stream:
        return [r for r in csv.DictReader(stream)
                if r["status"] == "inside" and r["expnum"] not in PRIMARY]


def lookup(strip):
    low, high, south, north = strip
    payload = {
        "outfields": ["archive_filename", "md5sum", "filesize", "EXPNUM",
                      "ifilter", "MJD-OBS", "exposure", "proposal"],
        "search": [["instrument", "decam"], ["proc_type", "instcal"], ["prod_type", "image"],
                   ["ra_center", low, high], ["dec_center", south, north], ["exposure", 30, 1800]],
    }
    raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "180", "--retry", "2",
                                   f"{API}/adv_search/find/?limit=20000",
                                   "-H", "Content-Type: application/json", "--data", json.dumps(payload)])
    reply = json.loads(raw)
    if not isinstance(reply, list) or len(reply) > 20000:
        raise ValueError(f"Incomplete or invalid archive query for {strip}")
    return reply[1:]


def metadata():
    strips = [(36, 44, 8, 15), (44, 52, 10, 17), (52, 60, 12, 18)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        files = {Path(row["archive_filename"]).name: row
                 for group in pool.map(lookup, strips) for row in group}
    for r in selected():
        item = files[r["archive_file"]]
        mjd = float(item["MJD-OBS"]) + float(item["exposure"]) / 172800
        if (str(item["EXPNUM"]) != r["expnum"] or item["ifilter"].split()[0] != r["band"]
                or float(item["exposure"]) != float(r["seconds"])
                or abs(mjd - float(r["mjd_mid"])) > 1e-8):
            raise ValueError(f"Incorrect metadata for {r['archive_file']}")
        yield {**{k: r[k] for k in FIELDS if k in r}, "proposal": item["proposal"],
               "extension": str(int(r["hdu_idx"]) + 1), "md5sum": item["md5sum"],
               "archive_bytes": str(item["filesize"])}


def verify(row, path):
    with fits.open(path) as hdus:
        primary, ccd = hdus
        h = primary.header
        mid = h["MJD-OBS"] + h["EXPTIME"] / 172800
        if (str(h["EXPNUM"]) != row["expnum"] or h["PROPID"] != row["proposal"]
                or str(ccd.header["CCDNUM"]) != row["ccdnum"] or ccd.name != row["detector"]
                or h["FILTER"].split()[0] != row["band"] or h["EXPTIME"] != float(row["seconds"])
                or abs(mid - float(row["mjd_mid"])) * 86400 > 0.1):
            raise ValueError(f"Incorrect FITS metadata for {row['archive_file']}")
        info = ccd.fileinfo()
        size = path.stat().st_size
        if size != info["datLoc"] + info["datSpan"] or len(ccd.shape) != 2:
            raise ValueError(f"Incomplete FITS subset for {row['archive_file']}")
    with path.open("rb") as stream:
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    if row["subset_sha256"] != sha or row["subset_bytes"] != str(size):
        raise ValueError(f"Changed FITS subset for {row['archive_file']}")


def obtain(row, cache, fetch):
    path = cache / f"{row['expnum']}.fits"
    if path.exists() or not fetch:
        return verify(row, path)
    # The archive's HDU index starts at zero for the first detector, after the primary header.
    url = f"{API}/retrieve/{row['md5sum']}/?hdus=0,{row['extension']}"
    part = path.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--max-time", "180", "--retry", "2",
                    "-o", str(part), url], check=True)
    verify(row, part)
    part.replace(path)
    print(path.name, row["detector"], row["subset_bytes"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fetch", action="store_true", help="download missing CCDs and verify all")
    mode.add_argument("--metadata", action="store_true", help="check the archive IDs only")
    args = parser.parse_args()
    with MANIFEST.open() as stream:
        rows = list(csv.DictReader(stream))
    for row, expected in zip(rows, selected(), strict=True):
        if any(row[k] != expected[k] for k in row.keys() & expected.keys()):
            raise ValueError("Manifest and coverage disagree")
        if int(row["extension"]) != int(expected["hdu_idx"]) + 1:
            raise ValueError("Detector extension differs from the original inventory")
    if args.metadata:
        for row, live in zip(rows, metadata(), strict=True):
            if any(row[k] != value for k, value in live.items()):
                raise ValueError(f"Metadata changed for {row['expnum']}")
        print(f"Verified {len(rows)} archive records")
        return
    if args.fetch:
        args.cache.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(obtain, r, args.cache, args.fetch) for r in rows]
        for job in jobs:
            job.result()
    print(f"Verified {len(rows)} CCDs")


if __name__ == "__main__":
    main()
