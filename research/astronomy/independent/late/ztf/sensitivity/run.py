"""Inject simulated C024-like sources into cached ZTF science frames off the nominal path."""

import argparse
import csv
import hashlib
import io
import runpy
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from astropy.io import fits

HERE = Path(__file__).resolve().parent
ZTF = runpy.run_path(str(HERE.parent / "measure.py"))
DISK = ZTF["DISK"]
ORIGIN = ZTF["ORIGIN"]
TRACKS = np.array(list(product((-44, -16, 16, 44), repeat=2)))
MAG = np.arange(21.5, 24, 0.5)
CASES = ["blank", *(f"{m:.1f}" for m in MAG)]
BAND = {"g": 0.7, "r": 0., "i": -0.2}


def calibration(row):
    header = fits.getheader(ZTF["FETCH"]["CACHE"] / f"{row['expid']}.fits")
    first, second = str(header["PCOLOR"]).lower().replace(" ", "").split("-")
    color = BAND[first] - BAND[second]
    magnitude = MAG + BAND[row["filter"][-1]]
    zp = float(header["MAGZP"])
    slope = float(header["CLRCOEFF"])
    signal = 10 ** (0.4 * (zp + slope * color - magnitude))
    if not np.all(np.isfinite(signal) & (signal > 0)):
        raise ValueError(f"Invalid calibration for {row['expid']}")
    return signal, [zp, slope, header["PCOLOR"], color, *signal]


def injection(frame, signal):
    result = np.empty((len(CASES), len(TRACKS), len(DISK)))
    pixels = frame.plate.all_world2pix(frame.position + TRACKS / frame.degree, 0)
    y, x = np.indices(frame.data.shape)
    for k, (px, py) in enumerate(pixels):
        offsets = TRACKS[k] + DISK
        result[0, k] = frame.sample(offsets)
        profile = np.exp(-((x - px)**2 + (y - py)**2) / (2 * frame.width**2))
        profile /= profile.sum()
        for j, flux in enumerate(signal, start=1):
            values, median, scatter = frame.normalize(frame.data + flux * profile)
            # Undo the temporary scale from normalize and retain the original one.
            fixed = (values * scatter + median - frame.median) / frame.scatter
            result[j, k] = frame.sample(offsets, image=fixed)
    return result


def simulate(row):
    record = [row["year"], row["expid"], row["filter"]]
    if row["status"] != "ok":
        return None, [*record, row["status"], *([""] * 9)]
    try:
        signal, coeffs = calibration(row)
        frame = ZTF["Frame"](row)
    except (OSError, KeyError, ValueError, TypeError) as error:
        return None, [*record, type(error).__name__, *([""] * 9)]
    if hashlib.sha256(frame.data.astype(">f8").tobytes()).hexdigest() != row["pixel_sha256"]:
        raise ValueError(f"Different cutout for {row['expid']}")
    return injection(frame, signal), [*record, "ok", *coeffs]


def controls(year):
    with (HERE.parent / "summary.csv").open() as stream:
        row, = [r for r in csv.DictReader(stream) if r["year"] == year]
    count = int(row["controls"])
    if row["outcome"].startswith("inconclusive") or count < 100:
        return count, None
    median, scatter = float(row["median"]), float(row["scatter"])
    with (HERE.parent / "tracks.csv").open() as stream:
        peaks = [float(r["peak"]) for r in csv.DictReader(stream)
                 if r["year"] == year and (int(r["east"]) or int(r["north"])) and r["peak"]]
    if len(peaks) != count or scatter <= 0 or not np.isfinite([median, scatter, *peaks]).all():
        raise ValueError(f"Invalid calibration or too few original controls for {year}")
    return count, (median, scatter, np.array(peaks))


def evaluate(year, rows):
    control_count, reference = controls(year)
    weights = np.array([float(r["weight"]) for r in rows])
    cube = np.full((len(rows), len(CASES), len(TRACKS), len(DISK)), np.nan)
    records = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i, (values, record) in enumerate(pool.map(simulate, rows)):
            records.append(record)
            if values is not None:
                cube[i] = values
    retained = np.array([r[3] == "ok" for r in records])
    weight_fraction = np.sum(weights[retained]**2) / (weights @ weights)
    trials = []
    counts = []
    for case, values in zip(CASES, cube.transpose(1, 0, 2, 3), strict=True):
        raw = ZTF["coadd"](values, weights, weights @ weights)
        valid = np.isfinite(raw)
        usable = (valid.mean(axis=1) >= 0.9) & valid[:, ORIGIN]
        info = [year, case, retained.sum(), weight_fraction]
        if reference is None or not usable.any():
            for i, (east, north) in enumerate(TRACKS):
                trials.append([year, case, east, north, valid[i].sum(), *([""]*5), "inconclusive"])
            counts.append([*info, 0, len(TRACKS), "", "", control_count, "", "", "", "inconclusive"])
            print(year, case, "inconclusive", flush=True)
            continue
        median, scatter, peaks = reference
        scaled = (raw - median) / scatter
        passed = 0
        for i, (east, north) in enumerate(TRACKS):
            record = [year, case, east, north, valid[i].sum()]
            if not usable[i]:
                trials.append([*record, "", "", "", "", "", "inconclusive"])
                continue
            best = np.nanargmax(scaled[i])
            peak = scaled[i, best]
            higher = int(np.sum(peaks >= peak))
            success = peak >= 5 and higher == 0
            passed += int(success)
            trials.append([*record, scaled[i, ORIGIN], *DISK[best], peak, higher,
                           "pass" if success else "fail"])
        n = int(usable.sum())
        counts.append([*info, n, len(TRACKS)-n, passed, passed/n, len(peaks), peaks.max(),
                       median, scatter, "evaluated"])
        print(year, case, f"{passed}/{n} passed", flush=True)
    return counts, trials, records


def write(filename, fields, rows, check):
    path = HERE / filename
    stream = io.StringIO()
    table = csv.writer(stream, lineterminator="\n")
    header = fields.split()
    table.writerow(header)
    for row in rows:
        if len(row) != len(header):
            raise ValueError(f"Unexpected columns for {filename}")
        table.writerow([f"{v:.10f}" if isinstance(v, float) else v for v in row])
    if check:
        if path.read_text() != stream.getvalue():
            raise ValueError(f"Changed output in {filename}")
    else:
        path.write_text(stream.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare cached replay with the saved tables")
    args = parser.parse_args()
    outputs = [[], [], []]
    rows = ZTF["FETCH"]["rows"]()
    with (HERE.parent / "frames.csv").open() as stream:
        measured = {r["expid"]: r for r in csv.DictReader(stream)}
    for row in rows:
        prior = measured[row["expid"]]
        row.update(status=prior["status"], pixel_sha256=prior["pixel_sha256"])
    for year in ("2024", "2025", "2026"):
        selected = [r for r in rows if r["year"] == year]
        if len(selected) != 64:
            raise ValueError(f"Unexpected exposure count in {year}")
        for out, new in zip(outputs, evaluate(year, selected), strict=True):
            out.extend(new)
    write("counts.csv", "year r_mag frames weight_fraction valid missing passed fraction controls "
          "control_max median scatter status",
          outputs[0], args.check)
    write("trials.csv", "year r_mag east north eligible_offsets center peak_e peak_n peak "
          "controls_at_least outcome", outputs[1], args.check)
    write("calibration.csv", "year expid filter status magzp clrcoeff pcolor color "
          "dn_21_5 dn_22 dn_22_5 dn_23 dn_23_5", outputs[2], args.check)


if __name__ == "__main__":
    main()
