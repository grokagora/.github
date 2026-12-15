"""Rebuild the pre-arc coverage screen from the public candidate release."""

import argparse
import csv
import io
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVISION = "8a4843a7ce89b6bf69aca327899eda2b490d9e92"
HUB = "https://huggingface.co"


def fetch(url):
    return subprocess.check_output(["curl", "-fsSL", "--max-time", "30", "--retry", "2", url],
                                   text=True)


def screen():
    index = json.loads(fetch(f"{HUB}/api/datasets?search=decam-tno-candidates"))
    dataset, = [r["id"] for r in index if r["_id"] == "6b0660f219749bb64a1c31e0"]

    def table(name):
        text = fetch(f"{HUB}/datasets/{dataset}/resolve/{REVISION}/{name}.csv")
        return list(csv.DictReader(io.StringIO(text)))

    def inspect(name):
        start = min(float(row["mjd_utc"]) for row in table(f"bodies/{name}/positions"))
        earlier = [r for r in table(f"bodies/{name}/decam_coverage")
                   if not r["detected_rows"] and float(r["mjd_mid"]) < min(start - 1, 58849)]
        usable = [r for r in earlier if float(r["off_pointing_deg"]) < 1
                  and float(r["expected_snr"] or 0) >= 5 and float(r["sigma_arcsec"]) <= 35]
        return name, f"{start:.6f}", len(earlier), " ".join(r["exposure"] for r in usable)

    source = table("bodies/C024/positions")
    with (HERE / "c024.csv").open() as f:
        for local, original in zip(csv.DictReader(f), source, strict=True):
            if any(original[key] != value for key, value in local.items()):
                raise ValueError("Original C024 positions differ from the saved coordinates")
    names = [r["id"] for r in table("candidates") if r["id"] != "C023"
             and r["evidence"] == "seen once in another archive"]
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["id", "first_mjd", "earlier_frames", "eligible_frames"])
    with ThreadPoolExecutor(3) as pool:
        writer.writerows(pool.map(inspect, names))
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = screen()
    path = HERE / "shortlist.csv"
    if args.write:
        path.write_text(result, newline="")
    elif path.read_text() != result:
        raise SystemExit("Shortlist mismatch")
    print(result)
