"""Test three predicted C023 positions against NOIRLab Source Catalog DR2."""

import argparse
import csv
import io
import json
import math
import os
import subprocess
from itertools import product
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
RELEASE = "8a4843a7ce89b6bf69aca327899eda2b490d9e92"
QUERY = "https://datalab.noirlab.edu/query/query"
JPL = "https://ssd-api.jpl.nasa.gov/sb_ident.api"
COLUMNS = """select m.exposure,m.measid,m.objectid,m.ra,m.dec,m.mag_auto,m.magerr_auto,
m.raerr,m.decerr,m.flags,o.ndet from nsc_dr2.object o
join nsc_dr2.meas m on o.id=m.objectid where """
REGIONS = [
    "q3c_radial_query(o.ra,o.dec,35.361712,15.57576,0.015) and m.mjd between 57591 and 57592",
    "q3c_radial_query(o.ra,o.dec,36.415652,15.805527,0.07) and m.mjd between 58051 and 58052 "
    "and m.ccdnum in (32,37) and m.mag_auto between 21.54 and 23.54 and m.flags=0",
]
FIELDS = [
    ("2016-07-22_10:28:23", "02-21-26.32", "15-34-28.94"),
    ("2017-10-25_06:00:36", "02-25-39.51", "15-48-18.02"),
]


def request(endpoint, params, headers=""):
    url = endpoint + "?" + urlencode(params)
    return subprocess.check_output(
        ["curl", "-fsS", "--max-time", "120", "--header", "@-", url],
        text=True, input=headers,
    )


def check_predictions(predictions):
    name = "decam-tno-candidates"
    index = json.loads(request("https://huggingface.co/api/datasets", {"search": name}))
    dataset, = [item["id"] for item in index if item["_id"] == "6b0660f219749bb64a1c31e0"]
    url = f"https://huggingface.co/datasets/{dataset}/resolve/{RELEASE}/bodies/C023/decam_coverage.csv"
    raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "30", url], text=True)
    records = {row["exposure"]: row for row in csv.DictReader(io.StringIO(raw))}
    for pred in predictions:
        row = records[pred["exposure"]]
        if row["detected_rows"] or any(row[k] != v for k, v in pred.items()):
            raise SystemExit("Candidate predictions differ from the source release")
    print("Verified predictions.csv")


def fetch_catalog():
    token = os.environ.get("DATALAB_TOKEN")
    if not token:
        raise SystemExit("Set DATALAB_TOKEN to the Data Lab client's public ANON_TOKEN.")
    rows = []
    for condition in REGIONS:
        params = dict(sql=COLUMNS + condition, ofmt="csv", out="", drop=False)
        params["async"] = False
        data = request(QUERY, params, f"X-DL-AuthToken: {token}\n")
        if not data.startswith("exposure,measid,"):
            raise ValueError("Unexpected NSC result")
        rows.extend(csv.DictReader(io.StringIO(data)))
    return sorted(rows, key=lambda row: row["measid"])


def known_objects():
    for date, ra, dec in FIELDS:
        params = {
            "mpc-code": "W84", "obs-time": date, "sb-class": "TNO,CEN",
            "fov-ra-center": ra, "fov-dec-center": dec,
            "fov-ra-hwidth": 0.1, "fov-dec-hwidth": 0.1,
            "two-pass": "true", "suppress-first-pass": "true", "req-elem": "false",
        }
        result = json.loads(request(JPL, params))
        if result["signature"]["version"] != "1.1":
            raise ValueError("Unexpected JPL API version")
        if result.get("warning") == "no matching records":
            print(date, "no JPL matches")
        else:
            for obj in result["data_second_pass"]:
                print(date, obj[0], obj[5], "arcsec away")


def offset(row, pred):
    dec = float(pred["pred_dec"])
    east = (float(row["ra"]) - float(pred["pred_ra"])) * math.cos(math.radians(dec))
    return east * 3600, (float(row["dec"]) - dec) * 3600


def nearby(rows, pred, shift):
    radius = 2 * float(pred["sigma_arcsec"])
    return [r for r in rows if r["exposure"].startswith(pred["exposure"] + "_")
            and r["flags"] == "0" and abs(float(r["mag_auto"]) - float(pred["V_pred"])) <= 1
            and math.dist(shift, offset(r, pred)) <= radius]


def evaluate(rows, predictions):
    july, first, second = predictions
    matches = [r for r in nearby(rows, july, (0, 0)) if r["ndet"] == "1"]
    controls = []
    for shift in product(range(-224, 225, 32), range(-64, 65, 32)):
        a = nearby(rows, first, shift)
        b = nearby(rows, second, shift)
        residuals = [(math.dist(offset(x, first), offset(y, second)), x, y)
                     for x, y in product(a, b)]
        pairs = [(x, y) for error, x, y in residuals if error <= 0.4]
        singles = [(x, y) for x, y in pairs if x["ndet"] == y["ndet"] == "1"]
        best = min((error for error, _, _ in residuals), default=None)
        controls.append([*shift, len(a), len(b), len(pairs), len(singles),
                         "" if best is None else f"{best:.4f}"])
        if shift == (0, 0):
            print(f"2017 target has {len(singles)} single-detection pair(s)")
            for x, y in singles:
                matches.extend([x, y])
    if len(matches) != 3 or len({r["exposure"] for r in matches}) != 3:
        raise ValueError("Expected a single match per exposure")
    results = []
    for row, pred in zip(matches, predictions, strict=True):
        dx, dy = offset(row, pred)
        distance = math.hypot(dx, dy)
        results.append([pred["mjd_mid"], row["measid"], row["ra"], row["dec"], row["raerr"],
                        row["decerr"], pred["band"], row["mag_auto"], row["magerr_auto"],
                        f"{dx:.4f}", f"{dy:.4f}", f"{distance:.4f}"])
    shifted = [r for r in controls if r[:2] != [0, 0]]
    print(f"{sum(r[4] > 0 for r in shifted)} of {len(shifted)} shifted fields match the motion")
    return results, controls


def output(name, header, rows, check):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    path = HERE / name
    if check:
        if path.read_text() != out.getvalue():
            raise SystemExit(f"Recomputed {name} differs")
        print(f"Verified {name}")
    else:
        path.write_text(out.getvalue(), newline="")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare results without writing")
    parser.add_argument("--live", action="store_true", help="recheck NSC records and query JPL")
    args = parser.parse_args()
    with (HERE / "catalog.csv").open() as f:
        rows = list(csv.DictReader(f))
    with (HERE / "predictions.csv").open() as f:
        predictions = list(csv.DictReader(f))
    if args.live:
        check_predictions(predictions)
        if fetch_catalog() != rows:
            raise SystemExit("Live NSC query differs from catalog.csv")
        print("Verified catalog.csv")
        known_objects()
    results, controls = evaluate(rows, predictions)
    output("matches.csv", "mjd_mid measid ra dec raerr decerr band mag_auto magerr_auto "
           "east_arcsec north_arcsec separation_arcsec", results, args.check)
    output("controls.csv", "east_arcsec north_arcsec first_count second_count motion_pairs "
           "singleton_pairs best_motion_error_arcsec", controls, args.check)


if __name__ == "__main__":
    main()
