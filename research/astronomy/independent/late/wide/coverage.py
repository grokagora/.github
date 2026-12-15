"""Requery the unrestricted CADC instrument index and ESO image metadata."""

import csv
from collections import Counter
import subprocess
from urllib.parse import urlencode

import numpy as np

from ephem import RAW, elements, forecast, geocentric
from fetch import ESA, fetch

SSOIS = "https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/cadcbin/ssos/ssosclf.pl"
ESO = "https://archive.eso.org/tap_obs/sync"
OBS = """SELECT TOP 100000 dp_id,instrument,ra,dec,mjd_obs,exposure,filter_path,dp_tech,release_date
FROM dbo.raw WHERE ra BETWEEN 42 AND 61 AND dec BETWEEN 10 AND 18
AND mjd_obs BETWEEN 59184 AND 61389 AND dp_cat='SCIENCE'
AND (dp_tech LIKE 'IMAGE%' OR instrument IN ('VIRCAM','OMEGACAM','OmegaCAM','WFI'))"""
RED = """SELECT TOP 100000 dp_id,instrument_name,s_ra,s_dec,t_min,t_max,t_exptime,s_fov,filter,abmaglim
FROM ivoa.ObsCore WHERE s_ra BETWEEN 42 AND 61 AND s_dec BETWEEN 10 AND 18
AND t_max>=59184 AND t_min<=61389 AND dataproduct_type='image'"""


def inventory(fit):
    params = dict(search="orbel", **elements(fit), epoch1="2020 12 01", epoch2="2026 12 14",
                  eellipse=3, eunits="arcminutes", extres="yes", xyres="no", format="tsv")
    path = fetch(SSOIS + "?" + urlencode(params), "ssos.tsv")
    with path.open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    print("SSOIS", Counter(r["Telescope/Instrument"] for r in rows))
    for row in rows:
        if not row["Telescope/Instrument"].startswith("ESA-"):
            continue
        name = row["Image"]
        path = RAW / (name + ".hdr")
        if not path.exists():
            subprocess.run(["curl", "-fsSL", "--max-time", "60", "--max-filesize", "500000",
                            ESA + "rawHeader?imageName=" + name, "-o", str(path)], check=True)
        print(name, "header bytes", path.stat().st_size)


def eso(fit):
    days = np.arange(59184, 61400)
    lon, lat = geocentric(fit, days).T
    for name, query in [("raw", OBS), ("red", RED)]:
        params = dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query)
        path = fetch(ESO + "?" + urlencode(params), f"eso_{name}.csv")
        with path.open() as stream:
            rows = list(csv.DictReader(stream))
        best = {}
        for r in rows:
            if name == "raw":
                stamp = float(r["mjd_obs"]) + float(r["exposure"] or 0) / 172800
                ra, dec, camera = float(r["ra"]), float(r["dec"]), r["instrument"]
            else:
                stamp = 0.5 * (float(r["t_min"]) + float(r["t_max"]))
                ra, dec, camera = float(r["s_ra"]), float(r["s_dec"]), r["instrument_name"]
            east = (ra - np.interp(stamp, days, lon)) * np.cos(np.radians(dec))
            dist = float(np.hypot(east, dec - np.interp(stamp, days, lat)))
            best[camera] = min(best.get(camera, np.inf), round(dist, 4))
        print("ESO", name, len(rows), "closest center in degrees", best)


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    solution = forecast.solution()
    inventory(solution)
    eso(solution)
