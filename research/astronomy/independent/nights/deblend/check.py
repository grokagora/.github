"""Recompute the protocol decisions and recovery counts without image downloads."""

import csv
from collections import Counter
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / f"{name}.csv").open() as stream:
        return list(csv.DictReader(stream))


def require(ok, label):
    if not ok:
        raise ValueError(f"C024 difference test changed at {label}")


def coordinates(row):
    return int(row["east"]), int(row["north"])


def verify_rows(rows, sample, statistic):
    offsets = {coordinates(r) for r in rows}
    require(len(rows) == len(offsets) and coordinates(rows[0]) == (0, 0), sample)
    require(all(v in range(-56, 57, 8) for pair in offsets for v in pair), sample)
    center = float(rows[0][statistic])
    at_least = sum(float(r[statistic]) >= center for r in rows[1:])
    passed = int(rows[0]["match"]) == 1 and len(rows) >= 41 and at_least == 0
    print(f"{sample} {center:.2f} · {at_least}/{len(rows)-1} controls at least as high · "
          f"{'pass' if passed else 'fail'}")
    return at_least, passed


def rate():
    predicted = []
    for date in ("2024-07-14", "2024-07-16"):
        rows = [r for r in read("../predictions") if r["utc_mid"].startswith(date)]
        lo, hi = rows[0], rows[-1]
        hours = 24 * (float(hi["mjd_mid"]) - float(lo["mjd_mid"]))
        factor = math.cos(math.radians((float(hi["dec_deg"]) + float(lo["dec_deg"])) / 2))
        predicted.append([(float(hi[k]) - float(lo[k])) * s * 3600 / hours
                          for k, s in (("ra_deg", factor), ("dec_deg", 1))])
    return tuple((a+b)/2 for a, b in zip(*predicted))


def motion():
    data = read("motion")
    velocity = rate()
    for r in data:
        error = math.dist(velocity, [float(r["v_e"]), float(r["v_n"])])
        require(abs(error - float(r["rate_error"])) < 1e-6, "velocity")
        offsets, improvement = [], []
        for j in (1, 2):
            offsets.append(math.hypot(float(r[f"fit{j}_e"]), float(r[f"fit{j}_n"])))
            delta = max(0, float(r[f"moving{j}"]))**2 - max(0, float(r[f"stationary{j}"]))**2
            require(abs(float(r[f"delta{j}"]) - delta) < 0.0003, "per-night improvement")
            improvement.append(float(r[f"delta{j}"]))
        total = float(r["delta"])
        require(abs(sum(improvement) - total) <= 2e-6, "joint improvement")
        match = total >= 16 and min(improvement) > 0 and max(offsets) <= 0.75 and error <= 1
        require(int(r["match"]) == match, "motion criteria")
    for sample, count in (("primary", 4), ("burst_only", 2), ("ps1", 3)):
        rows = [r for r in data if r["sample"] == sample]
        require(len(rows) == 75 and verify_rows(rows, sample, "delta") == (count, False), sample)
        for key in ("exact1", "exact2"):
            require(all(float(r[key]) < float(rows[0][key]) for r in rows[1:]), key)
    for sample, count in (("inject_22.5", 20), ("inject_23.0", 2)):
        rows = [r for r in data if r["sample"] == sample]
        require(len(rows) == 24 and sum(int(r["match"]) for r in rows) == count, sample)
    require(len(data) == 273, "motion table length")


def contrast():
    data = read("contrast")
    for r in data:
        match = float(r["peak"]) >= 5 and math.hypot(float(r["offset_e"]), float(r["offset_n"])) <= 0.75
        require(int(r["match"]) == match, "peak criteria")
    for sample, count in (("sep_i", 2), ("oct_r", 44)):
        rows = [r for r in data if r["sample"] == sample]
        require(verify_rows(rows, sample, "peak") == (count, False), sample)


def check():
    detectors = read("detectors")
    require(len(detectors) == 45 and len({r["subset_sha256"] for r in detectors}) == 39, "detectors")
    images = Counter((r["date"], r["expnum"] + "-" + r["detector"]) for r in detectors)
    images.update((r["date"], "ps1-" + r["band"]) for r in read("references"))
    require(images == Counter((r["date"], r["image"]) for r in read("calibration")), "calibration")
    motion()
    contrast()


if __name__ == "__main__":
    check()
