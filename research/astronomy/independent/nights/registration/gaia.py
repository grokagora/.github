"""Cache one public Gaia DR3 comparison field per UTC date."""

import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
CATALOG = HERE / ".gaia"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def fetch(row):
    day = row["utc_mid"][:10]
    path = CATALOG / f"{day}.csv"
    if path.exists():
        return
    query = f"""SELECT ra,dec,pmra,pmdec,phot_g_mean_mag
        FROM gaiadr3.gaia_source
        WHERE 1=CONTAINS(POINT('ICRS',ra,dec),
                  CIRCLE('ICRS',{row['ra_deg']},{row['dec_deg']},0.125))
        AND phot_g_mean_mag BETWEEN 14 AND 20.5
        AND pmra IS NOT NULL AND pmdec IS NOT NULL AND ruwe < 1.6"""
    params = urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query))
    temp = path.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "120",
                    TAP + "?" + params, "-o", str(temp)], check=True)
    with temp.open() as stream:
        stars = list(csv.DictReader(stream))
    if not stars or "pmra" not in stars[0]:
        raise ValueError(f"Bad Gaia response for {day}")
    temp.replace(path)
    print(day, len(stars), flush=True)


if __name__ == "__main__":
    CATALOG.mkdir(exist_ok=True)
    fields = {}
    with (HERE.parent / "predictions.csv").open() as stream:
        for record in csv.DictReader(stream):
            fields.setdefault(record["utc_mid"][:10], record)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(fetch, fields.values()))
