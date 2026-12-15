"""Test predicted C024 field coverage at Subaru, without using science images."""

import argparse
import csv
import importlib.util
import io
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
from astropy.time import Time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERVICE = "https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/cadcbin/ssos/fixedssos.pl"
spec = importlib.util.spec_from_file_location("forecast", ROOT / "nights/forecast.py")
forecast = importlib.util.module_from_spec(spec)
spec.loader.exec_module(forecast)
trajectory = forecast.load("trajectory.py")
COLUMNS = ("image field filter seconds mjd_start mjd_mid utc_mid ra_deg dec_deg "
           "minor_arcsec major_arcsec field_match ext x y").split()


def predictions():
    with (ROOT / "deep/subaru.csv").open() as stream:
        frames = [r for r in csv.DictReader(stream)
                  if r["target"] == "C024" and 59526 <= float(r["mjd"]) < 59528]
    if len(frames) != 12:
        raise ValueError("Unexpected Subaru selection")
    times = [float(r["mjd"]) + float(r["seconds"]) / 172800 for r in frames]
    positions, cov = trajectory.predict(forecast.solution(), ["T09"] * len(times), times, True)
    for r, mid, xy, matrix in zip(frames, times, positions, cov, strict=True):
        axes = np.sqrt(np.linalg.eigvalsh(matrix))
        yield [r["image"], "", r["band"], r["seconds"], r["mjd"], f"{mid:.11f}",
               Time(mid, format="mjd").isot, *(f"{v:.9f}" for v in xy),
               *(f"{v:.6f}" for v in axes)]


def query(xy):
    params = dict(pos=",".join(xy), extres="yes", xyres="yes", format="tsv", telinst="Subaru/HSC")
    response = subprocess.check_output(["curl", "-fsSL", "--max-time", "50", "--retry", "2",
                                        f"{SERVICE}?{urlencode(params)}"], text=True)
    records = csv.DictReader(io.StringIO(response), delimiter="\t")
    if not records.fieldnames or "Image" not in records.fieldnames:
        raise ValueError("Invalid CADC response")
    return {r["Image"]: r for r in records}


def match(row):
    fields = query(row[7:9])
    r = fields.get(row[0])
    if not r:
        return [*row, "no", "", "", ""]
    if r["Filter"] != row[2] or r["Exptime"] != row[3] or r["Telescope/Instrument"] != "Subaru/HSC":
        raise ValueError(f"Different CADC metadata for {row[0]}")
    row[1] = r["Image_target"]
    return [*row, "yes", r["Ext"], r.get("X", ""), r.get("Y", "")]


def run(archive):
    rows = list(predictions())
    path = HERE / "fields.csv"
    if not archive:
        with path.open() as stream:
            records = list(csv.reader(stream))[1:]
        for row, stored in zip(rows, records, strict=True):
            if row[0] != stored[0] or row[2:] != stored[2:11]:
                raise ValueError(f"Changed forecast for {row[0]}")
        print(f"Verified {len(rows)} forecasts")
        return
    with ThreadPoolExecutor(max_workers=2) as pool:
        records = list(pool.map(match, rows))
    with path.open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(records)
    print(sum(r[11] == "yes" for r in records), "of", len(records), "indexed fields")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true", help="repeat the public CADC metadata queries")
    run(parser.parse_args().archive)
