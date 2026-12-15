"""Fetch the named CFHT processed cutouts and Gaia DR3 calibration fields."""

import csv
from concurrent.futures import ThreadPoolExecutor
import subprocess
from urllib.parse import urlencode

from predictions import ROOT, RAW, NIGHTS, REFS

DATA = "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/data/pub/CFHT/"
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"


def fetch(url, dest):
    if dest.exists():
        return
    print(dest.name, flush=True)
    part = dest.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "120",
                    "--max-filesize", "30000000", url, "-o", str(part)], check=True)
    part.replace(dest)


def header(frame):
    fetch(f"{DATA}{frame}p.fits.fz?meta=true", RAW / f"{frame}.hdr")


def image(row):
    ext = row["ext"]
    frame = row["frame"]
    params = urlencode({"cutout": f"[{ext}]"})
    fetch(f"{DATA}{frame}p.fits.fz?{params}", RAW / f"{frame}-{ext}.fits")


def stars(row):
    ra, dec = row["ra_deg"], row["dec_deg"]
    query = ("SELECT source_id,ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source "
             f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.31)) "
             "AND phot_g_mean_mag<20.5")
    params = urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query))
    fetch(f"{GAIA}?{params}", RAW / (row["field"] + ".csv"))


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    with (ROOT / "predictions.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(header, [*NIGHTS[0], *NIGHTS[1], *REFS]))
        jobs = [pool.submit(stars, row) for row in rows if int(row["frame"]) in (1729722, 1891049)]
        jobs += [pool.submit(image, row) for row in rows if row["role"] != "exclude"]
        for job in jobs:
            job.result()
