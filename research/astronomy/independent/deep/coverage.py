"""Reproduce the CFHT and Subaru metadata screens without reading pixels."""

import csv
from collections import Counter
import io
import sys
from urllib.parse import urlencode

import numpy as np

from fetch import fetch
from predictions import ROOT, RAW, Track, project

SERVICE = "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync"
SSOIS = "https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/cadcbin/ssos/ssosclf.pl"
FIELD = """SELECT TOP 100000 obs_id,s_ra,s_dec,t_min,t_max,t_exptime,access_url
FROM ivoa.ObsCore WHERE obs_collection='CFHT' AND dataproduct_type='image'
AND instrument_name='MegaPrime' AND s_ra BETWEEN 0 AND 60 AND s_dec BETWEEN 0 AND 22
AND t_exptime>=5 AND t_min BETWEEN 51544 AND 61400 AND access_url LIKE '%p'"""
WCS = {
    "CD1_1": "cd11", "CD1_2": "cd12", "CD2_1": "cd21", "CD2_2": "cd22",
    "CRPIX1": "refCoord_coord1_pix", "CRPIX2": "refCoord_coord2_pix",
    "CRVAL1": "refCoord_coord1_val", "CRVAL2": "refCoord_coord2_val",
    "nx": "dimension_naxis1", "ny": "dimension_naxis2",
}
# Rounded elements from the original observations, used only for a wide metadata search.
ELEMENTS = {
    "C023": ("2018-10-24", 39.36143, 0.197183, 3.6977, 238.9331, 117.5405, 30.2502),
    "C024": ("2018-11-10", 64.91772, 0.432451, 4.459, 163.4423, 258.8353, 353.136),
}


def query(adql, name):
    params = urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql))
    dest = RAW / name
    fetch(f"{SERVICE}?{params}", dest)
    with dest.open() as stream:
        return list(csv.DictReader(stream))


def footprints(ids, target):
    columns = ",".join("c.position_axis_function_" + key for key in WCS.values())
    names = ",".join(f"'cadc:CFHT/{n}p.fits.fz'" for n in ids)
    sql = f"""SELECT a.uri,t.name,{columns} FROM caom2.Artifact a
      JOIN caom2.Part t ON a.artifactID=t.artifactID
      JOIN caom2.Chunk c ON t.partID=c.partID WHERE a.uri IN ({names})"""
    frames = {n: [] for n in ids}
    for r in query(sql, f"{target}-chips.csv"):
        n = r["uri"].split("/")[-1].split("p.")[0]
        h = {key: r["position_axis_function_" + val] for key, val in WCS.items()}
        frames[n].append((r["name"], h))
    return frames


def cfht(target, track, rows):
    dates = np.array([(float(r["t_min"]) + float(r["t_max"])) / 2 for r in rows])
    sample = np.arange(51179, 61403, 3)
    lon, lat = track.predict(sample).T
    ra, dec = np.interp(dates, sample, lon), np.interp(dates, sample, lat)
    east = (np.array([float(r["s_ra"]) for r in rows]) - ra) * np.cos(np.radians(dec))
    north = np.array([float(r["s_dec"]) for r in rows]) - dec
    idx = np.flatnonzero((np.abs(east) < 0.80) & (np.abs(north) < 0.65))
    images = [rows[i]["obs_id"] for i in idx]
    chips = footprints(images, target)
    positions = track.predict(dates[idx])
    for n, mjd, sky in sorted(zip(images, dates[idx], positions)):
        if int(mjd) in track.nights:
            continue
        margins = []
        for ext, h in chips[n]:
            x, y = project(h, *sky)
            distance = min(x - 1, y - 1, int(h["nx"]) - x, int(h["ny"]) - y)
            margins.append((distance, ext))
        edge, ext = max(margins)
        yield [target, n, f"{mjd:.9f}", len(margins), ext, f"{edge:.1f}"]


def subaru(target, track):
    elements = dict(zip(("epoch", "a", "e", "i", "longi", "peri", "anom"), ELEMENTS[target]))
    params = dict(search="orbel", **elements, epoch1="1999 01 01", epoch2="2026 12 14",
                  eellipse=6, eunits="arcminutes", extres="yes", xyres="no",
                  format="tsv", telinst=["Subaru/HSC", "Subaru/SuprimeCam"])
    dest = RAW / f"{target}.tsv"
    fetch(SSOIS + "?" + urlencode(params, doseq=True), dest)
    with dest.open() as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            mjd = float(row["MJD"])
            if int(mjd) not in track.nights:
                yield [target, row["Image"], f"{mjd:.8f}", row["Filter"], row["Exptime"], row["Ext"]]


def main():
    RAW.mkdir(exist_ok=True)
    rows = query(FIELD, "mega.csv")
    print("CFHT processed fields", len(rows))
    near, unresolved = [], []
    for target in ELEMENTS:
        track = Track(target)
        near.extend(cfht(target, track, rows))
        fields = list(subaru(target, track))
        print(target, "unused Subaru fields by MJD", Counter(int(float(r[2])) for r in fields))
        unresolved.extend(fields)
    outputs = [("cfht.csv", ["target", "frame", "mjd_mid", "chips", "nearest_ext", "margin_px"], near),
               ("subaru.csv", ["target", "image", "mjd", "band", "seconds", "ext"], unresolved)]
    for name, columns, data in outputs:
        stream = io.StringIO()
        csv.writer(stream, lineterminator="\n").writerows([columns, *data])
        if "--check" in sys.argv:
            if (ROOT / name).read_text() != stream.getvalue():
                raise SystemExit(f"{name} changed")
        else:
            (ROOT / name).write_text(stream.getvalue())


if __name__ == "__main__":
    main()
