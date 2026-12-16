"""Score a fixed two-eclipse ephemeris and 162 time shifts against TESS images."""

import argparse
import csv
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from astropy.io import fits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fetch import RAW, predictions, sectors

Y, X = np.indices((11, 11)) - 5
RADIUS = np.maximum(abs(X), abs(Y))
SHIFTS = np.arange(10, 91)[:, None] * np.array([-.005, .005])


def stamp(row, sector):
    with ZipFile(RAW / f"{row['tic']}-{sector}.zip") as archive:
        name, = [name for name in archive.namelist() if name.endswith(".fits")]
        data = archive.read(name)
    with fits.open(BytesIO(data), memmap=False) as hdus:
        h = hdus[0].header
        coords = np.array([float(row[k]) for k in ("ra_deg", "dec_deg")])
        if h["SECTOR"] != sector or np.max(abs(coords - [h["RA_OBJ"], h["DEC_OBJ"]])) > 1e-5:
            raise ValueError(f"Incorrect metadata for {name}")
        table = hdus[1].data
        t = table["TIME"].astype(float)
        img = table["FLUX"].astype(float)
        usable = (table["QUALITY"] == 0) & np.isfinite(t) & np.isfinite(img).all(axis=(1, 2))
    t, img = t[usable], img[usable]
    if not np.all(np.diff(t) > 0):
        raise ValueError(f"Invalid timestamps for {name}")
    sky = np.median(img[:, RADIUS > 3], axis=1)
    flux = img[:, RADIUS <= 1].sum(axis=1) - 9 * sky
    return t, img, flux


def events(data, period, zero, images=False):
    for sector, (t, img, flux) in data.items():
        epochs = np.arange(np.ceil((t[0] - zero) / period), np.floor((t[-1] - zero) / period) + 1)
        for center in zero + period * epochs:
            dt = t - center
            early = (dt >= -.24) & (dt <= -.11)
            late = (dt >= .11) & (dt <= .24)
            core = abs(dt) <= .025
            if core.sum() < 2 or early.sum() < 3 or late.sum() < 3:
                continue
            baseline = early | late
            contrast = np.median(flux[baseline]) - np.median(flux[core])
            diff = None
            if images:
                diff = np.median(img[baseline], axis=0) - np.median(img[core], axis=0)
                diff -= np.median(diff[RADIUS > 3])
            yield sector, center, contrast, diff


def score(sample):
    if len(sample) < 6 or len({r[0] for r in sample}) < 3:
        return np.nan
    return np.median([r[2] for r in sample])


def measure(row, data, kind):
    p = float(row["period_day"])
    zero = float(row["primary_hmjd"]) - 56999.5 + .0008
    if kind == "secondary":
        zero += p * float(row["second_phase"])
    sample = list(events(data, p, zero, True))
    target = score(sample)
    comparisons = [score(list(events(data, p, zero + p * s))) for s in SHIFTS.flat]
    controls = np.array(comparisons)
    controls = controls[np.isfinite(controls)]
    npos = sum(int(r[2] > 0) for r in sample)
    median = np.median(controls)
    scale = 1.4826 * np.median(abs(controls - median))
    robust = (target - median) / scale
    stack = np.median([r[3] for r in sample], axis=0)
    y, x = np.unravel_index(np.argmax(np.where(RADIUS <= 2, stack, -np.inf)), stack.shape)
    passed = (len(controls) >= 140 and npos >= .75 * len(sample) and target > 0
              and target > max(controls) and robust >= 5)
    result = [row["tic"], kind, len(sample), len({r[0] for r in sample}), npos,
              f"{target:.5f}", len(controls), f"{max(controls):.5f}", f"{robust:.4f}",
              x - 5, y - 5, int(passed)]
    return result, sample, comparisons, stack


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", choices=["results", "events", "shifts"], default="results")
    kind_table = parser.parse_args().table
    report = csv.writer(sys.stdout, lineterminator="\n")
    header = {
        "results": "tic type events sectors positive median_e_per_s controls best_control robust_score dx dy pass",
        "events": "tic type sector center_btjd missing_e_per_s",
        "shifts": "tic type phase_shift median_e_per_s",
    }
    report.writerow(header[kind_table].split())
    for row in predictions():
        data = {sector: stamp(row, sector) for sector in sectors(row)}
        for kind in ("primary", "secondary"):
            result, sample, comparisons, _ = measure(row, data, kind)
            if kind_table == "results":
                report.writerow(result)
            if kind_table == "events":
                for sector, t, flux, _ in sample:
                    report.writerow([row["tic"], kind, sector, f"{t:.7f}", f"{flux:.5f}"])
            if kind_table == "shifts":
                for phase, score_value in zip(SHIFTS.flat, comparisons, strict=True):
                    report.writerow([row["tic"], kind, f"{phase:.3f}", f"{score_value:.5f}"])


if __name__ == "__main__":
    main()
