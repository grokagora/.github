"""Evaluate the frozen annual C024 stacks and the same searches on offset tracks."""

import argparse
import csv
import gzip
import hashlib
import io
import runpy
import warnings
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import FITSFixedWarning, WCS
from astropy.wcs.utils import proj_plane_pixel_scales
from scipy.ndimage import gaussian_filter, map_coordinates

HERE = Path(__file__).resolve().parent
FETCH = runpy.run_path(str(HERE / "fetch.py"))
GRID = np.mgrid[-5:6, -5:6].reshape(2, -1).T * 10
STEPS = np.mgrid[-6:7, -6:7].reshape(2, -1).T
DISK = STEPS[np.sum(STEPS**2, axis=1) <= 36] / 4
ORIGIN = int(np.flatnonzero(np.all(DISK == 0, axis=1))[0])
TARGET = int(np.flatnonzero(np.all(GRID == 0, axis=1))[0])


def location_scale(values):
    median = np.nanmedian(values)
    scatter = 1.4826 * np.nanmedian(np.abs(values-median))
    if not np.isfinite(scatter) or scatter <= 0:
        raise ValueError("Invalid scale")
    return median, scatter


class Frame:
    def __init__(self, row):
        path = FETCH["CACHE"] / f"{row['expid']}.fits"
        FETCH["verify"](row, path)
        self.row = row
        data, header = fits.getdata(path, header=True)
        self.data = data.astype(float)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", FITSFixedWarning)
            self.plate = WCS(header)
        if not self.plate.has_celestial:
            raise ValueError("Invalid WCS")
        self.scale = np.mean(proj_plane_pixel_scales(self.plate)) * 3600
        self.position = np.array([float(row[k]) for k in ("ra", "dec")])
        self.degree = np.array([np.cos(np.deg2rad(self.position[1])), 1.0]) * 3600
        self.width = float(row["seeing"]) / (2.355 * self.scale)
        x, y = self.plate.world_to_pixel_values(*self.position)
        j, i = np.indices(self.data.shape)
        self.region = np.maximum(abs(i-x), abs(j-y)) * self.scale <= 60
        self.image, self.median, self.scatter = self.normalize(self.data)

    def normalize(self, data):
        finite = np.isfinite(data)
        valid = np.ones_like(finite)
        filtered = np.zeros_like(data, dtype=float)
        for width, sign in ((self.width, 1), (4*self.width, -1)):
            wt = gaussian_filter(finite.astype(float), width, mode="constant")
            values = gaussian_filter(np.where(finite, data, 0.), width, mode="constant")
            filtered += sign * values / wt.clip(1e-12)
            valid &= wt >= 0.95
        filtered[~valid] = np.nan
        median, scatter = location_scale(filtered[self.region])
        return (filtered - median) / scatter, median, scatter

    def sample(self, offsets, image=None):
        coordinates = self.position + np.asarray(offsets) / self.degree
        xy = self.plate.all_world2pix(coordinates, 0)
        values = map_coordinates(self.image if image is None else image, xy[:, ::-1].T,
                                 order=1, cval=np.nan)
        return np.clip(values, -4, 4)

def coadd(values, weights, planned):
    valid = np.isfinite(values)
    norm = np.sum(valid * weights[:, None, None]**2, axis=0)
    eligible = (valid.sum(axis=0) >= 52) & (norm >= 0.8*planned)
    signal = np.nansum(values * weights[:, None, None], axis=0)
    return np.where(eligible, signal / np.sqrt(norm.clip(1e-12)), np.nan)


def year_stack(year, rows, omissions=None):
    weights = np.array([float(r["weight"]) for r in rows])
    dates = np.array([int(float(r["mjd_mid"])) for r in rows])
    planned = weights @ weights
    offsets = (GRID[:, None, :] + DISK).reshape(-1, 2)
    values = np.full((len(rows), len(GRID), len(DISK)), np.nan)
    records = []
    for i, row in enumerate(rows):
        if omissions and row["expid"] in omissions:
            records.append([year, row["expid"], omissions[row["expid"]], weights[i], *([""]*8)])
            continue
        try:
            frame = Frame(row)
            values[i] = frame.sample(offsets).reshape(len(GRID), -1)
            path = FETCH["CACHE"] / f"{row['expid']}.fits"
            header = fits.getheader(path)
            records.append([year, row["expid"], "ok", weights[i], frame.median, frame.scatter,
                            frame.scale, frame.width, float(row["seeing"]),
                            header["SEEING"]*frame.scale, header["MAGLIM"],
                            hashlib.sha256(frame.data.astype(">f8").tobytes()).hexdigest()])
        except (OSError, KeyError, ValueError) as error:
            print("Excluded", row["expid"], type(error).__name__)
            records.append([year, row["expid"], type(error).__name__, weights[i], *([""]*8)])

    raw = coadd(values, weights, planned)
    valid = np.isfinite(raw)
    accepted = (valid.mean(axis=1) >= 0.90) & valid[:, ORIGIN]
    controls = accepted.copy()
    controls[TARGET] = False
    failures = []
    if not accepted[TARGET]:
        failures.append("target coverage")
    if controls.sum() < 100:
        failures.append("control coverage")
    if not failures:
        try:
            median, scatter = location_scale(raw[controls, ORIGIN])
        except ValueError:
            failures.append("control scale")
    if failures:
        reason = "inconclusive from insufficient " + ", ".join(failures)
        count = np.isfinite(values[:, TARGET, ORIGIN]).sum()
        print(year, reason, count, "images at center", valid[TARGET].sum(), "valid target offsets",
              controls.sum(), "valid controls")
        tracks = [[year, *shift, flags.sum(), *([""]*5)]
                  for shift, flags in zip(GRID, valid, strict=True)]
        summary = [year, count, "", "", controls.sum(), *([""]*8), reason]
        return summary, records, tracks, [], []

    scaled = (raw - median) / scatter
    peak = np.where(valid, scaled, -np.inf).argmax(axis=1)
    indices = np.arange(len(GRID))
    best = scaled[indices, peak]
    tracks = []
    contributions = []
    for k, (east, north) in enumerate(GRID):
        if not accepted[k]:
            tracks.append([year, east, north, valid[k].sum(), *([""]*5)])
            continue
        rank = 1 + np.sum((best >= best[k]) & accepted & (indices != k))
        tracks.append([year, east, north, valid[k].sum(), scaled[k, ORIGIN],
                       *DISK[peak[k]], best[k], rank])
        for i, row in enumerate(rows):
            contributions.append([year, row["expid"], east, north, weights[i],
                                  values[i, k, ORIGIN], values[i, k, peak[k]]])

    selected = values[:, TARGET, peak[TARGET]]
    jackknife = []
    for date in np.unique(dates):
        keep = (dates != date) & np.isfinite(selected)
        score = (weights[keep] @ selected[keep] / np.linalg.norm(weights[keep]) - median) / scatter
        jackknife.append([year, date, int(keep.sum()), score])
    sham_index = [np.flatnonzero((GRID[:, 0] == (10 if d % 2 == 0 else -10)) &
                                 (GRID[:, 1] == 0))[0] for d in dates]
    sham = values[np.arange(len(rows)), sham_index, ORIGIN]
    wrong = (coadd(sham[:, None, None], weights, planned)[0, 0] - median) / scatter
    ties = int(np.sum(best[controls] >= best[TARGET]))
    passed = best[TARGET] >= 5 and not ties
    summary = [year, np.isfinite(selected).sum(), median, scatter, controls.sum(),
               scaled[TARGET, ORIGIN], *DISK[peak[TARGET]], best[TARGET], ties,
               min(r[-1] for r in jackknife), wrong, int(passed), "pass" if passed else "fail"]
    print(year, "offset", DISK[peak[TARGET]], f"score {best[TARGET]:.3f}, controls ≥ {ties},",
          f"drop-one minimum {summary[10]:.3f}, wrong track {wrong:.3f}")
    return summary, records, tracks, contributions, jackknife


def table(name, header, rows, check):
    path = HERE / name
    data = io.StringIO()
    writer = csv.writer(data, lineterminator="\n")
    writer.writerow(header.split())
    for row in rows:
        writer.writerow([f"{v:.10f}" if isinstance(v, float) and np.isfinite(v)
                         else "" if isinstance(v, float) else v for v in row])
    content = data.getvalue().encode()
    if check:
        saved = gzip.decompress(path.read_bytes()) if name.endswith(".gz") else path.read_bytes()
        if content != saved:
            raise ValueError(f"{name} changed")
        print("Verified", name)
    elif name.endswith(".gz"):
        path.write_bytes(gzip.compress(content, mtime=0))
    else:
        path.write_bytes(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--year", choices=("2024", "2025", "2026"), help="read one split without writing")
    args = parser.parse_args()
    outputs = [[], [], [], [], []]
    rows = FETCH["rows"]()
    omissions = {}
    if args.check:
        with (HERE / "frames.csv").open(newline="") as stream:
            omissions = {r["expid"]: r["status"] for r in csv.DictReader(stream) if r["status"] != "ok"}
    for year in ("2024", "2025", "2026"):
        if args.year and args.year != year:
            continue
        records = [r for r in rows if r["year"] == year]
        summary, *details = year_stack(year, records, omissions)
        outputs[0].append(summary)
        for out, new in zip(outputs[1:], details, strict=True):
            out.extend(new)
    if args.year:
        return
    first, second, third = outputs[0]
    if all(r[12] != "" for r in outputs[0]):
        distance = np.linalg.norm(np.subtract(first[6:8], second[6:8]))
        replication = np.linalg.norm(third[6:8] - np.mean([first[6:8], second[6:8]], axis=0))
        support = bool(first[12] and second[12] and distance <= 1)
        print(f"Offset differences {distance:.3f} and {replication:.3f} arcsec")
        print("Two-year support", support, "Replication", bool(support and third[12] and replication <= 1))
    else:
        print("Incomplete coverage. See each year's outcome separately.")
    specs = [
        ("summary.csv", "year count median scatter controls center peak_e peak_n peak "
                        "controls_at_least jackknife_min wrong_track pass outcome"),
        ("frames.csv", "year expid status weight median scatter pixel_scale sigma_px "
                       "archive_seeing header_seeing header_maglim pixel_sha256"),
        ("tracks.csv", "year east north valid center peak_e peak_n peak rank"),
        ("contributions.csv.gz", "year expid east north weight center peak"),
        ("jackknife.csv", "year omitted_mjd count peak_score"),
    ]
    for (name, header), out in zip(specs, outputs, strict=True):
        table(name, header, out, args.check)


if __name__ == "__main__":
    main()
