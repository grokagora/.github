"""Find short ZTF sequences along the frozen C024 orbit from image metadata only."""

import argparse
import csv
import io
import runpy
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
from astropy.time import Time

ROOT = Path(__file__).resolve().parent
API = "https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci"
END = "2026-12-16"
CORNER = [f"{axis}{k}" for k in range(1, 5) for axis in ("ra", "dec")]
COLUMNS = ["filefracday", "field", "filtercode", "ccdid", "qid", "expid", "obsjd", "exptime",
           "seeing", "maglimit", "infobits", "ipac_pub_date", *CORNER]


def trajectory():
    model = runpy.run_path(str(ROOT / "../../nights/forecast.py"))["solution"]()
    model[0].SITES["I41"] = (243.14022, 0.836325, 0.546877)
    predict = runpy.run_path(str(ROOT / "../../trajectory.py"))["predict"]
    return lambda dates: predict(model, ["I41"] * len(dates), dates)


def regions(predict):
    dates = np.arange(Time("2021-01-01").mjd, Time(END).mjd + 1)
    sky = predict(dates)
    for year in range(2021, 2027):
        start = Time(f"{year}-01-01").mjd
        stop = Time(f"{year+1}-01-01" if year < 2026 else END).mjd
        positions = sky[(dates >= start) & (dates <= stop)]
        lo = positions.min(axis=0)
        hi = positions.max(axis=0)
        ra, dec = (lo + hi) / 2
        width, height = hi - lo + 0.4
        params = dict(POS=f"{ra:.5f},{dec:.5f}", SIZE=f"{width:.5f},{height:.5f}",
                      WHERE=f"obsjd>={start+2400000.5} and obsjd<{stop+2400000.5}",
                      COLUMNS=",".join(COLUMNS), ct="csv")
        yield year, API + "?" + urlencode(params, safe=",")


def download(item):
    year, url = item
    path = ROOT / f".{year}.csv"
    print(year, "query", url[:140], flush=True)
    raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "180", "--retry", "1", url])
    table = list(csv.DictReader(io.StringIO(raw.decode())))
    if not table or not set(COLUMNS) <= set(table[0]):
        raise ValueError(f"{year} query failed {raw[:160]}")
    path.write_bytes(raw)
    print(year, len(table), flush=True)


def fetch(predict):
    with ThreadPoolExecutor(max_workers=2) as workers:
        list(workers.map(download, regions(predict)))

def unit(coords):
    ra, dec = np.moveaxis(np.deg2rad(coords), -1, 0)
    return np.stack((np.cos(ra)*np.cos(dec), np.sin(ra)*np.cos(dec), np.sin(dec)), axis=-1)


def clearance(sky, vertices):
    polygons = unit(vertices)
    normals = np.cross(polygons, np.roll(polygons, -1, axis=1))
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    interior = np.sign(np.sum(normals * polygons.mean(axis=1, keepdims=True), axis=-1))
    dot = np.sum(normals * unit(sky)[:, None], axis=-1)
    return np.rad2deg(np.arcsin(np.min(dot * interior, axis=1))) * 3600


def screen(predict):
    rows = []
    for path in sorted(ROOT.glob(".20??.csv")):
        with path.open(newline="") as stream:
            rows.extend(csv.DictReader(stream))
    times = np.array([float(r["obsjd"]) - 2400000.5 + float(r["exptime"])/172800 for r in rows])
    sky = predict(times)
    corners = np.array([[float(r[k]) for k in CORNER] for r in rows]).reshape(-1, 4, 2)
    edge = clearance(sky, corners)
    selected = {}
    for i in np.argsort(times):
        r = rows[i]
        if edge[i] <= 0 or r["ipac_pub_date"][:10] >= END:
            continue
        key = r["expid"]
        if key in selected and float(selected[key]["edge_arcsec"]) > edge[i]:
            continue
        selected[key] = {**{k:r[k] for k in COLUMNS[:12]}, "mjd_mid":f"{times[i]:.8f}",
                         "ra":f"{sky[i,0]:.7f}", "dec":f"{sky[i,1]:.7f}", "edge_arcsec":f"{edge[i]:.2f}"}
    print(len(rows), "quadrants,", len(selected), "distinct exposures at forecast")
    return list(selected.values())


def depth(rows):
    if not rows:
        return 0
    return 20 + 1.25*np.log10(sum(10**(0.8*(float(r['maglimit'])-20)) for r in rows))


def eligible(row):
    return (not int(row["infobits"]) and float(row["edge_arcsec"]) >= 45
            and 0 < float(row["seeing"] or 0) and 0 < float(row["maglimit"] or 0) < 30)

def red_limit(rows):
    # Illustrative object colors g-r = 0.7 and r-i = 0.2.
    colors = {"zg": 0.7, "zr": 0., "zi": -0.2}
    return depth([dict(row, maglimit=float(row["maglimit"])-colors[row["filtercode"]]) for row in rows])

def effective(row):
    return float(row["maglimit"]) - {"zg": 0.7, "zr": 0., "zi": -0.2}[row["filtercode"]]


def plan(rows):
    for year in ("2024", "2025", "2026"):
        pool = [r for r in rows if r["filefracday"].startswith(year) and eligible(r)
                and float(r["edge_arcsec"]) >= 70]
        ranked = sorted(pool, key=lambda r: (-effective(r), r["filefracday"]))
        if len(ranked) < 64:
            raise ValueError(f"Too few exposures for {year}")
        keep = sorted(ranked[:64], key=lambda r: r["filefracday"])
        print(year, len(keep), len({r["filefracday"][:8] for r in keep}),
              Counter(r["filtercode"] for r in keep), f"depth {red_limit(keep):.3f}")
        for r in keep:
            weight = 10**(0.4*(effective(r)-20))
            yield [year, r["filefracday"], r["field"], r["filtercode"], r["ccdid"], r["qid"],
                   r["expid"], r["mjd_mid"], r["ra"], r["dec"], r["seeing"], r["edge_arcsec"],
                   f"{effective(r):.6f}", f"{weight:.8f}"]


def windows(rows):
    for year in range(2021, 2027):
        good = [r for r in rows if r["filefracday"].startswith(str(year)) and eligible(r)]
        daily = {}
        for r in good:
            daily.setdefault(int(float(r["mjd_mid"])), []).append(r)
        print(year, len(good), len(daily), sum(len(d)>1 for d in daily.values()))
        for length in (1, 2, 3, 7, 30, 90):
            choices = [[r for i in range(length) for r in daily.get(day+i, [])]
                       for day in sorted(daily)]
            best = max(choices, key=red_limit)
            count = Counter(r["filtercode"] for r in best)
            red = [r for r in best if r["filtercode"] == "zr"]
            yield [year, length, best[0]["filefracday"][:8], best[-1]["filefracday"][:8],
                   len({r["filefracday"][:8] for r in best}), count["zg"], count["zr"], count["zi"],
                   f"{depth(red):.3f}" if red else "", f"{depth(best):.3f}",
                   f"{red_limit(best):.3f}"]


def table(name, header, rows, check):
    path = ROOT / name
    data = io.StringIO()
    writer = csv.writer(data, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    if not check:
        path.write_text(data.getvalue())
        return
    if data.getvalue() != path.read_text():
        raise ValueError(f"{name} changed")
    print("Verified", name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    predict = trajectory()
    if args.live:
        fetch(predict)
        rows = screen(predict)
        table("inventory.csv", rows[0], [r.values() for r in rows], args.check)
    with (ROOT / "inventory.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    sky = predict([float(r["mjd_mid"]) for r in rows])
    np.testing.assert_allclose(sky, [[float(r["ra"]), float(r["dec"])] for r in rows],
                               rtol=0, atol=1e-7)
    table("forecast.csv", "year stamp field filter ccd qid expid mjd_mid ra dec seeing "
          "edge_arcsec r_limit weight".split(), plan(rows), args.check)
    table("windows.csv", "year days start end nights g r i r_only flat_color r_limit".split(),
          windows(rows), args.check)


if __name__ == "__main__":
    main()
