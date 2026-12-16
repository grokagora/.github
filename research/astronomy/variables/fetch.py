"""Retrieve only the frozen set of TESSCut stamps from MAST."""
import csv
from pathlib import Path
import subprocess
from urllib.parse import urlencode
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
RAW = HERE / ".raw"
URL = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
SECTORS = (14, 21, 24, 40, 48, 53)


def sectors(row):
    # The coverage list for this star lacks two of the planned visits.
    return (14, 40, 48, 53) if row["tic"] == "236763654" else SECTORS


def predictions():
    with (HERE / "predictions.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


def download(row, sector):
    path = RAW / f"{row['tic']}-{sector}.zip"
    if not path.exists():
        params = dict(ra=row["ra_deg"], dec=row["dec_deg"], x=11, y=11, units="px", sector=sector)
        payload = subprocess.check_output(["curl", "--max-time", "180", "--retry", "2", "-fsSL",
                                           URL + "?" + urlencode(params)])
        path.write_bytes(payload)
    with ZipFile(path) as archive:
        file, = [name for name in archive.namelist() if name.endswith(".fits")]
        if not file.startswith(f"tess-s{sector:04}-") or archive.testzip() is not None:
            raise ValueError(f"Bad TESSCut stamp for {row['tic']}, sector {sector}")
    print(path.name, path.stat().st_size, flush=True)


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    for sector in SECTORS:
        for row in predictions():
            if sector in sectors(row):
                download(row, sector)
