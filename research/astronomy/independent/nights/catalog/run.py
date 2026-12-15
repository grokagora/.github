"""Compare the first registered centroid on each supported night with SkyBoT."""

import argparse
import csv
import io
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
API = "https://ssp.imcce.fr/webservices/skybot/api/conesearch.php"
COLUMNS = ("date expnum mjd_mid ra_deg dec_deg objects nearest class separation_arcsec "
           "nearest_error_arcsec max_error_arcsec error_ge_distance url").split()


def read(name):
    with (HERE.parent / name).open() as stream:
        return list(csv.DictReader(stream))


def positions():
    frames = {r["expnum"]: r for r in read("predictions.csv")}
    centroids = read("registration/astrometry.csv")
    for night in read("nights.csv"):
        if night["result"] != "supported":
            continue
        date = night["date"]
        matched = [r for r in centroids if r["utc_mid"][:10] == date and r["flag"] == "measured"]
        first = min(matched, key=lambda r: r["utc_mid"])
        exp = first["expnum"]
        if first["utc_mid"] != frames[exp]["utc_mid"]:
            raise ValueError(f"Exposure time mismatch for {exp}")
        yield date, exp, frames[exp]["mjd_mid"], first["ra_deg"], first["dec_deg"]


def compare(point):
    date, exp, mjd, ra, dec = point
    url = (f"{API}?-ep={float(mjd) + 2400000.5:.8f}&-ra={ra}&-dec={dec}"
           "&-rd=0.1&-loc=W84&-mime=text&-output=basic&-filter=0")
    result = subprocess.check_output(["curl", "-fsSL", "--max-time", "60", "--retry", "2", url],
                                     text=True)
    lines = result.splitlines()
    if not any(s.strip() == "# Flag: 1" for s in lines):
        raise ValueError(f"Check SkyBoT status for {date}")
    rows = [[x.strip() for x in s.split("|")] for s in lines if not s.startswith("#") and "|" in s]
    if not rows or any(len(r) != 12 for r in rows):
        raise ValueError(f"Unexpected SkyBoT response for {date}")
    nearest = min(rows, key=lambda row: float(row[7]))
    identity = nearest[0] if nearest[0].isdigit() else nearest[1]
    maximum = max(float(r[6]) for r in rows)
    overlap = sum(float(r[6]) >= float(r[7]) for r in rows)
    return [*point, len(rows), identity, nearest[4], nearest[7], nearest[6], maximum, overlap, url]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare live responses to the saved summary")
    args = parser.parse_args()
    saved = HERE / "summary.csv"
    output = io.StringIO()
    table = csv.writer(output, lineterminator="\n")
    table.writerow(COLUMNS)
    with ThreadPoolExecutor(max_workers=2) as pool:
        for record in pool.map(compare, positions()):
            print(record[0], *record[5:-1], flush=True)
            table.writerow(record)
    if args.check:
        if output.getvalue() != saved.read_text():
            raise SystemExit("Current catalog results differ from the snapshot")
    else:
        saved.write_text(output.getvalue())
