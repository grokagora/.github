"""Measure the preregistered motion and transfer tests in DECam cutouts."""

import argparse
import csv
import hashlib
import io
import runpy
import warnings
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import FITSFixedWarning, WCS
from astropy.wcs.utils import proj_plane_pixel_scales
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter

ROOT = Path(__file__).resolve().parent
FETCH = runpy.run_path(str(ROOT / "fetch.py"))
ROWS = list(FETCH["rows"]())
PRIMARY = [r for r in ROWS if FETCH["PRIMARY"] in r["frame"]]
REFERENCE = PRIMARY[15]
AXIS = np.array([float(REFERENCE[k]) for k in ("axis_e", "axis_n")])
NORMAL = np.array([-AXIS[1], AXIS[0]])
GRID = np.mgrid[-12:13, -12:13].reshape(2, -1).T
DISK = GRID[np.sum(GRID**2, axis=1) <= 144] / 10
EDGE = 5
warnings.simplefilter("ignore", FITSFixedWarning)


def point(row):
    return np.array([float(row["ra"]), float(row["dec"])])


class Image:
    def __init__(self, row):
        self.row = row
        path = ROOT / ".cutouts" / row["name"]
        data, header = fits.getdata(path, header=True)
        self.digest = hashlib.sha256(path.read_bytes()).hexdigest()
        self.expnum = header["EXPNUM"]
        self.ccd = header["CCDNUM"]
        self.plate = WCS(header)
        mid = header["MJD-OBS"] + header["EXPTIME"] / 172800
        if abs(mid - float(row["mjd_mid"])) * 86400 > 2:
            raise ValueError("midpoint mismatch")
        if header["PROPID"] != row["proposal"] or header["FILTER"].split()[0] != row["name"].split("_")[4]:
            raise ValueError("proposal or filter mismatch")
        if not self.plate.has_celestial or header.get("WCSCAL") != "Successful":
            raise ValueError("missing WCS calibration")
        self.scale = proj_plane_pixel_scales(self.plate) * 3600
        blurred = gaussian_filter(data.astype(float), 0.55 / self.scale[::-1])
        sky = np.nanmedian(blurred)
        scatter = 1.4826 * np.nanmedian(np.abs(blurred - sky))
        if not np.isfinite(scatter) or scatter <= 0:
            raise ValueError("invalid noise")
        self.values = (blurred - sky) / scatter
        self.position = point(row)
        self.cos = np.cos(np.deg2rad(self.position[1]))

    def sample(self, offsets, fixed=False):
        anchor = point(REFERENCE) if fixed else self.position
        ra, dec = (offsets / [3600 * self.cos, 3600] + anchor).T
        x, y = self.plate.world_to_pixel_values(ra, dec)
        height, width = self.values.shape
        margin = np.minimum(np.minimum(x, width-1-x) * self.scale[0],
                            np.minimum(y, height-1-y) * self.scale[1])
        values = map_coordinates(self.values, [y, x], order=1, cval=np.nan)
        values[margin < EDGE] = np.nan
        return np.clip(values, -15, 15)


def images(rows):
    frames = []
    for row in rows:
        try:
            frames.append(Image(row))
        except (OSError, ValueError, KeyError) as error:
            print("Excluded", row["frame"], error)
            frames.append(None)
    return frames


def samples(frames, offsets, fixed=False):
    return np.stack([f.sample(offsets, fixed) if f is not None else np.full(len(offsets), np.nan)
                     for f in frames])


def score(values, minimum):
    n = np.isfinite(values).sum(axis=0)
    return np.where(n >= minimum, np.nansum(values, axis=0) / np.sqrt(n.clip(1)), -np.inf)


def trial(frames):
    along = 0.15 * np.arange(-136, 137)
    cross = 0.15 * np.arange(-8, 9)
    strips = np.arange(-40, 41, 4)
    shape = (len(strips), len(cross), len(along))
    offsets = (along[None, None, :, None] * AXIS +
               (strips[:, None] + cross[None, :])[:, :, None, None] * NORMAL)
    values = samples(frames, offsets.reshape(-1, 2))
    early = score(values[:9], 6).reshape(shape)
    late = score(values[-9:], 6).reshape(shape)
    total = score(values, 24).reshape(shape)
    valid = np.isfinite(early + late + total)
    total[~valid] = -np.inf
    peaks = (total == maximum_filter(total, size=(1, 3, 3))) & (total >= 10)
    indices = np.argwhere(peaks & (early >= 4) & (late >= 4))
    print("Searched", len(strips), "strips,", len(indices), "peaks pass contrast cuts")
    passed = []
    for start in range(0, len(indices), 64):
        batch = indices[start:start+64]
        positions = offsets[tuple(batch.T)]
        local = (positions[:, None] + DISK).reshape(-1, 2)
        first = score(samples(frames[:9], local), 6).reshape(len(batch), -1)
        last = score(samples(frames[-9:], local), 6).reshape(len(batch), -1)
        stationary = score(samples(frames, local, fixed=True), 24).reshape(len(batch), -1)
        for k, (s, i, j) in enumerate(batch):
            p1 = DISK[first[k].argmax()]
            p2 = DISK[last[k].argmax()]
            mismatch = np.linalg.norm(p1 - p2)
            fixed = stationary[k].max()
            full = total[s, i, j]
            success = bool(np.isfinite(fixed) and mismatch <= 0.45 and full - fixed >= 1)
            passed.append([strips[s], *positions[k], full, early[s, i, j], late[s, i, j],
                           *p1, *p2, mismatch, fixed, int(success)])
    summary = []
    for k, strip in enumerate(strips):
        ok = [r for r in passed if r[0] == strip and r[-1]]
        summary.append([strip, int(valid[k].sum()), valid[k].size, int(peaks[k].sum()),
                        len(ok), max((r[3] for r in ok), default="")])
    targets = [r for r in passed if r[0] == 0]
    for r in sorted(targets, key=lambda a: -a[3]):
        print("Target peak", np.asarray(r).round(3))
    print("Control strips passing", sum(r[4] > 0 and r[0] != 0 for r in summary))
    return passed, summary


def save(name, header, rows, check):
    target = ROOT / name
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header.split())
    for row in rows:
        writer.writerow([f"{v:.6f}" if isinstance(v, float) else v for v in row])
    if check:
        if target.read_text() != out.getvalue():
            raise ValueError(f"{name} changed")
        print("Verified", name)
    else:
        target.write_text(out.getvalue())


def motion(check):
    frames = images(PRIMARY)
    if sum(f is not None for f in frames) < 24:
        raise ValueError("Insufficient primary frames")
    peaks, strips = trial(frames)
    save("peaks.csv", "strip east north moving first last first_e first_n last_e last_n "
         "motion_error stationary passed", peaks, check)
    save("strips.csv", "strip valid total maxima passed best", strips, check)
    return frames



def selected_offset():
    with (ROOT / "peaks.csv").open(newline="") as stream:
        passing = [r for r in csv.DictReader(stream) if r["strip"] == "0" and r["passed"] == "1"]
    if not passing:
        raise ValueError("No passing September candidate")
    top = max(passing, key=lambda r: float(r["moving"]))
    return np.array([float(top["east"]), float(top["north"])])


def transfer(frames, offset, controls):
    shifts = np.mgrid[-5:6, -5:6].reshape(2, -1).T * 6 if controls else np.zeros((1, 2), int)
    regions = (shifts[:, None] + DISK).reshape(-1, 2)
    projected, values = [], []
    for frame in frames:
        gain = np.array([float(frame.row[k]) for k in ("ee", "en", "ne", "nn")]).reshape(2, 2)
        shift = gain @ offset
        projected.append(shift)
        values.append(frame.sample(regions + shift))
    values = np.asarray(values).reshape(len(frames), len(shifts), -1)
    total = score(values, len(frames))
    results = []
    for index, (east, north) in enumerate(shifts):
        eligible = np.isfinite(total[index])
        if not eligible.any():
            results.append([east, north, 0, *[""]*(5 + len(frames))])
            continue
        peak = int(total[index].argmax())
        combined = total[index, peak]
        scores = values[:, index, peak]
        best = DISK[np.nanargmax(values[:, index], axis=1)]
        separation = np.linalg.norm(best[0] - best[-1])
        passed = combined >= 5 and min(scores) >= 2 and separation <= 0.6
        results.append([east, north, int(eligible.sum()), *DISK[peak], combined, *scores,
                        separation, int(passed)])
    details = []
    for frame, shift in zip(frames, projected, strict=True):
        target = point(frame.row) + shift / [3600 * frame.cos, 3600]
        x, y = frame.plate.world_to_pixel_values(*target)
        height, width = frame.values.shape
        margin = min(min(x, width-1-x)*frame.scale[0], min(y, height-1-y)*frame.scale[1])
        details.append([frame.row["frame"], f"{target[0]:.8f}", f"{target[1]:.8f}", float(margin)])
    return results, details


def other_nights(offset, check, extras):
    rows = [r for r in ROWS if r["frame"][4:] in FETCH["TRANSFER"]]
    frames = images(rows)
    if not all(frames):
        raise ValueError("Transfer needs both October frames")
    results, details = transfer(frames, offset, controls=True)
    save("october.csv", "east north valid peak_e peak_n score g r peak_separation passed", results, check)
    print("Transfer", results[len(results)//2])
    if extras:
        records = []
        for row in ROWS:
            if row["frame"][4:] not in FETCH["EXTRA"]:
                continue
            frame, = images([row])
            if not frame:
                continue
            test, report = transfer([frame], offset, controls=False)
            details.extend(report)
            frames.append(frame)
            records.append([row["frame"], *test[0][2:6], test[0][-1]])
        save("extra.csv", "frame valid peak_e peak_n score passed", records, check)
    save("transferred.csv", "frame ra dec edge_arcsec", details, check)
    return frames


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--extra", action="store_true")
    args = parser.parse_args()
    frames = motion(args.check)
    if args.transfer:
        frames += other_nights(selected_offset(), args.check, args.extra)
    save("cutouts.csv", "frame expnum ccd sha256",
         [[f.row["frame"], f.expnum, f.ccd, f.digest] for f in frames if f], args.check)
