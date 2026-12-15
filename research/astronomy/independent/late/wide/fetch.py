"""Fetch the eight frozen NEOCC FITS images and Gaia comparison fields."""

import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
RAW = HERE / ".raw"
ESA = "https://neo.ssa.esa.int/ImageDB-portlet/"
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"


def fetch(url, name):
    dest = RAW / name
    if dest.exists():
        return dest
    part = dest.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--max-time", "180", "--retry", "2",
                    "--max-filesize", "50000000", url, "-o", str(part)], check=True)
    if not part.stat().st_size:
        raise ValueError(f"No data for {name}")
    part.replace(dest)
    print(name, dest.stat().st_size, flush=True)
    return dest


def catalog(row):
    field = row["image"][:3]
    if field == "J04":
        ra, dec, size = 49.98, 13.735, 0.57
    else:
        ra, dec, size = 55.215, 15.277, 0.30
    query = f"""SELECT ra,dec,pmra,pmdec,phot_g_mean_mag
        FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),
                  CIRCLE('ICRS',{ra},{dec},{size}))
        AND phot_g_mean_mag BETWEEN 11 AND 20
        AND pmra IS NOT NULL AND pmdec IS NOT NULL AND ruwe < 1.6"""
    params = urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query))
    fetch(GAIA + "?" + params, field + ".csv")


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    with (HERE / "predictions.csv").open() as stream:
        images = list(csv.DictReader(stream))
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = [pool.submit(catalog, r) for r in images[::4]]
        for r in images:
            name = r["image"]
            jobs.append(pool.submit(fetch, ESA + "ImageDownloadServlet?imgName=" + name, name))
        for job in jobs:
            job.result()
