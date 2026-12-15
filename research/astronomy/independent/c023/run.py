"""Reproduce the C023 W84 forecast from archive exposure metadata, without pixels."""

import argparse
import csv
import importlib.util
import io
import json
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
from astropy.time import Time

ROOT = Path(__file__).resolve().parent
API = "https://astroarchive.noirlab.edu/api/adv_search/find/"
START = "2012-09-01"
END = "2026-12-16"
REGIONS = [
    ("2013-08-02", "2013-08-03", 29.25, 13.9),
    ("2015-10-11", "2015-10-12", 32.5, 14.8),
    ("2016-07-22", "2016-07-23", 35.4, 15.6),
    ("2017-10-24", "2017-10-27", 36.4, 15.8),
    ("2018-08-09", "2018-10-19", 39.15, 16.55),
    ("2018-11-01", "2019-01-04", 37.9, 16.1),
    ("2020-11-15", "2020-11-20", 42.1, 17.2),
    ("2023-08-30", "2023-09-18", 49.6, 18.85),
    ("2024-01-28", "2024-01-31", 47.2, 18.1),
    ("2025-09-30", "2025-10-28", 53.2, 19.5),
]


def state():
    spec = importlib.util.spec_from_file_location("orbit", ROOT / "../../orbit/run.py")
    orbit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(orbit)
    rows = orbit.original(False) + orbit.decam("c023/matches.csv", "ra", "dec")
    error, sigma = orbit.model(rows, planets=True)
    mask = np.ones(17, dtype=bool)
    return orbit, orbit.fit(error, sigma, mask, orbit.SEED)


def predict(orbit, fit, epochs, uncertainty=False):
    # Zero reference angles return absolute coordinates in arcseconds.
    targets = [("W84", t, 0, 0, np.nan) for t in epochs]
    residual, _ = orbit.model(targets, planets=True)
    sky = residual(fit.x) / 3600
    if not uncertainty:
        return sky
    scale = np.column_stack((np.cos(np.deg2rad(sky[:, 1])), np.ones(len(sky))))
    columns = []
    for step in np.diag(fit.x * 1e-5):
        delta = residual(fit.x + step) - residual(fit.x - step)
        columns.append(delta * scale / (2 * step.sum()))
    jac = np.stack(columns, axis=-1)
    covariance = np.linalg.inv(fit.jac.T @ fit.jac)
    return sky, jac, covariance


def archive(search, fields, hdu=False):
    payload = json.dumps(dict(outfields=fields, search=search)).encode()
    endpoint = "hdu" if hdu else "file"
    request = Request(f"{API}?limit=20000&rectype={endpoint}", data=payload,
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=180) as reply:
        header, *rows = json.load(reply)
    if len(rows) >= header["PARAMETERS"]["limit"]:
        raise RuntimeError("Exposure search may be truncated")
    return rows


def gap(box, sky):
    ra, dec = sky
    west, east, south, north = box
    x_gap = max(ra - east, west - ra) * np.cos(np.deg2rad(dec))
    return 3600 * max(x_gap, dec - north, south - dec)


def exposures(solution, cached=False):
    group = {}
    files = [["instrument", "decam"], ["prod_type", "image"]]
    for processing in ("raw", "instcal"):
        searches = files + [["proc_type", processing], ["ra_center", 23, 58],
                            ["dec_center", 10.5, 21.5], ["dateobs_center", START, END]]
        fields = ["archive_filename", "ra_center", "dec_center", "dateobs_center", "exposure",
                  "ifilter", "release_date", "proposal"]
        rows = (json.loads((ROOT / f".{processing}.json").read_text()) if cached
                else archive(searches, fields))
        epochs = Time([r["dateobs_center"] for r in rows], scale="utc").mjd
        sky = predict(*solution, epochs)
        centers = np.array([[r["ra_center"], r["dec_center"]] for r in rows])
        scale = np.column_stack((np.cos(np.deg2rad(sky[:, 1])), np.ones(len(rows))))
        distances = np.linalg.norm((centers - sky) * scale, axis=1)
        keep = np.flatnonzero(distances <= 1.4)
        print(processing, len(rows), "files,", len(keep), "nearby")
        for i in keep:
            r = rows[i]
            name = Path(r["archive_filename"]).name
            priority = (processing == "instcal", name.endswith(("v1.fits.fz", "a1.fits.fz")), name)
            group.setdefault(r["dateobs_center"], []).append((priority, r, sky[i]))
    boxes = {}
    for start, end, ra, dec in REGIONS:
        search = files + [["proc_type", "instcal"], ["dateobs_center", start, end],
                          ["ra_center", ra-2.0, ra+2.0], ["dec_center", dec-1.6, dec+1.6]]
        fields = ["archive_filename", "dateobs_center", "md5sum", "hdu:hdu_idx",
                  "hdu:ra_min", "hdu:ra_max", "hdu:dec_min", "hdu:dec_max"]
        rows = (json.loads((ROOT / f".{start}.json").read_text()) if cached
                else archive(search, fields, hdu=True))
        for row in rows:
            if row["hdu:ra_min"] is None:
                continue
            bounds = [float(row[key]) for key in fields[-4:]]
            boxes.setdefault(row["archive_filename"], []).append(
                (int(row["hdu:hdu_idx"]), bounds, row["md5sum"]))
    for date, matches in sorted(group.items()):
        (cal, _, name), r, sky = max(matches, key=lambda match: match[0])
        hdus = boxes.get(r["archive_filename"], [])
        idx, limits, digest = "", [""]*4, ""
        if cal:
            if not hdus: raise ValueError(name)
            idx, limits, digest = min(hdus, key=lambda box: gap(box[1], sky))
        yield [date, name, r["proposal"], r["exposure"], r["release_date"],
               r["ra_center"], r["dec_center"], len(hdus), idx, *limits, digest]


def forecast(solution, rows):
    times = Time([r["utc_mid"] for r in rows], scale="utc").mjd
    sky, jac, cov = predict(*solution, times, uncertainty=True)
    # Forecast an offset at other dates using only a hypothetical displacement
    # at the middle September exposure, with 0.15 arcsecond errors per axis.
    ref = next(i for i, row in enumerate(rows) if "230917_091721" in row["name"])
    gain = cov @ jac[ref].T @ np.linalg.inv(jac[ref] @ cov @ jac[ref].T + 0.15**2 * np.eye(2))
    projected = jac @ cov @ jac.transpose(0, 2, 1)
    variance, vectors = np.linalg.eigh(projected)
    major = vectors[:, :, 1] * np.sign(vectors[:, :1, 1])
    shifted = jac @ gain
    conditional = projected - shifted @ jac[ref] @ cov @ jac.transpose(0, 2, 1)
    for i, row in enumerate(rows):
        offset = ""
        if row["hdu_idx"]:
            bounds = [float(row[k]) for k in ("west", "east", "south", "north")]
            offset = f"{gap(bounds, sky[i]):.2f}"
        numbers = [*sky[i], *np.sqrt(variance[i]), *major[i], *shifted[i].ravel(),
                   np.sqrt(np.linalg.eigvalsh(conditional[i])[-1])]
        yield [row["name"][:17], f"{times[i]:.9f}", *(f"{v:.8f}" for v in numbers), offset]


def table(name, header, rows, check):
    path = ROOT / name
    data = io.StringIO()
    writer = csv.writer(data, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    if check:
        expected = list(csv.reader(io.StringIO(path.read_text())))
        actual = list(csv.reader(io.StringIO(data.getvalue())))
        for a, b in zip(expected, actual, strict=True):
            if a == b:
                continue
            if name != "predictions.csv" or a[0] != b[0] or a[-1] != b[-1]:
                raise ValueError(f"{name} mismatch at {a[0]}")
            np.testing.assert_allclose(np.array(a[1:-1], float), np.array(b[1:-1], float),
                                       rtol=0, atol=1e-6)
        print("Verified", name)
    else:
        path.write_text(data.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--cached", action="store_true")
    args = parser.parse_args()
    solution = state()
    if args.live or args.cached:
        table("exposures.csv", "utc_mid name proposal seconds release ra dec hdus hdu_idx "
              "west east south north md5", exposures(solution, args.cached), args.check)
    with (ROOT / "exposures.csv").open(newline="") as stream:
        entries = list(csv.DictReader(stream))
    table("predictions.csv", "frame mjd_mid ra dec sigma_minor sigma_major axis_e axis_n "
          "ee en ne nn conditional_major gap", forecast(solution, entries), args.check)
