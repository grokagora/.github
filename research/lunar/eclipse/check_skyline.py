"""Verify the frozen terrain predictions and reconstruct all peak comparisons offline."""

import argparse
import csv
import gzip
import hashlib
import json
from datetime import datetime, timedelta
from math import atan2, degrees
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).parent
LOCKS = {
    "geometry/horizon.csv": "72005446641cba882fa412573e08790785e612aae5aebafa884160a3926ec3fa",
    "geometry/terrain.csv": "0e3fd1b7dac560faab3e7bcfd35afe0318842bf9615bdceeacb7114d4f5b0e12",
    "dawn_rules.json": "9eacd9a8f89f003bab8893a4c9baf8fa295e6c490021fb53efa5140f711f0a9d",
}


def table(path):
    with (ROOT / path).open() as fp:
        return list(csv.DictReader(fp))


def geometry():
    for path, digest in LOCKS.items():
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{path} changed")
    sections = json.loads((ROOT / "geometry/sections.json").read_text())
    for site, data in sections.items():
        x, y = max(data["profile"][1:], key=lambda p: p[1] / p[0])
        if [x, y] != [data["crest_x_m"], data["crest_y_m"]] or abs(
            degrees(atan2(y, x)) - data["crest_alt_deg"]
        ) > 0.0001:
            raise ValueError(f"Check section {site}")
    close = table("geometry/nac.csv")
    if sum(int(r["azimuths"]) for r in close) != 2703 or any(
        float(r["min_regional_minus_local_deg"]) <= 0 for r in close
    ):
        raise ValueError("Check local clearance")
    records = table("geometry/terrain.csv")
    for r in records:
        elapsed = datetime.fromisoformat(r["first_light_utc"]) - datetime.fromisoformat(
            r["radial_utc"]
        )
        if int(elapsed.total_seconds()) != int(r["delay_s"]):
            raise ValueError(f"Bad terrain delay {r}")
    cables = table("catalog/cable_dawn.csv")
    for cap, n in [("15", 0), ("150", 24)]:
        valid = [
            r for r in cables if r["cap_min"] == cap and r["eligible"] == "1" and r["peak_utc"]
        ]
        if len(valid) != n or any(not r["sunrise_utc"].startswith("1974") for r in valid):
            raise ValueError("Check cable coverage")
    print("Verified 139 terrain predictions, 2,703 local azimuths and cable coverage")


def review():
    samples = {}
    with gzip.open(ROOT / "halfhours.csv.gz", "rt") as fp:
        for r in csv.DictReader(fp):
            if int(r["blocks"]) < 90 or not r["energy"]:
                continue
            mid = datetime.fromisoformat(r["utc"]) + timedelta(minutes=15)
            samples["S" + r["station"], mid] = float(r["energy"])
    rates = {
        (r["station"], r["utc"][:-1]): float(r["slope_deg_h"])
        for r in table("geometry/horizon.csv")
    }
    delays = {
        (r["station"], r["radial_utc"][:-1]): int(r["delay_s"])
        for r in table("geometry/terrain.csv")
    }
    data = table("skyline.csv")
    if len(data) != 139 or {(r["station"], r["dawn"]) for r in data} != set(delays):
        raise ValueError("Missing or repeated trial")
    for r in data:
        site, epoch = r["station"], r["dawn"]
        t = datetime.fromisoformat(epoch)
        start = t.replace(minute=15, second=0)
        candidates = [start + timedelta(minutes=i * 30) for i in range(-1, 51)]
        valid = [m for m in candidates if t <= m < t + timedelta(hours=24) and (site, m) in samples]
        peak = max(valid, key=lambda m: samples[site, m]) if len(valid) >= 36 else None
        check = {
            "peak": peak.isoformat() if peak else "",
            "valid": str(len(valid)),
            "split": "train" if t < datetime(1975, 7, 1) else "test",
            "lag_s": str(int((peak - t).total_seconds())) if peak else "",
            "light_s": str(delays[site, epoch]),
        }
        if (
            any(r[k] != v for k, v in check.items())
            or float(r["slope_deg_h"]) != rates[site, epoch]
        ):
            raise ValueError(f"Peak mismatch {r}")
    for site in ("S14", "S15", "S16"):
        good = [r for r in data if r["station"] == site and r["peak"]]
        early = [r for r in good if r["split"] == "train"]
        delay = median(float(r["lag_s"]) for r in early)
        angle = median(float(r["lag_s"]) * float(r["slope_deg_h"]) for r in early)
        lag = median(float(r["lag_s"]) - int(r["light_s"]) for r in early)
        for r in good:
            predictions = (delay, angle / float(r["slope_deg_h"]), lag + int(r["light_s"]))
            for name, p in zip(("delay", "angle", "terrain"), predictions, strict=True):
                if abs(float(r["lag_s"]) - p - float(r[name + "_error_s"])) > 0.00051:
                    raise ValueError(f"Prediction mismatch {r}")
    for site in ("S14", "S15", "S16", "all"):
        later = [
            r for r in data if r["peak"] and r["split"] == "test" and site in (r["station"], "all")
        ]
        scores = [
            mean(min(abs(float(r[k + "_error_s"])), 10800) for r in later) / 60
            for k in ("delay", "angle", "terrain")
        ]
        print(site, len(later), [round(x, 2) for x in scores])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry-only", action="store_true")
    args = parser.parse_args()
    geometry()
    if not args.geometry_only:
        review()
