"""Register CFHT exposures against Gaia DR3 and run the fixed two-night test."""

import csv
import io
import sys
from itertools import product

import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter
from scipy.spatial import cKDTree

from predictions import ROOT, RAW, headers, project

SCALE = 0.185
FLOOR = 1.4826


def stars(row, header):
    data = np.genfromtxt(RAW / (row["field"] + ".csv"), delimiter=",", names=True)
    years = (float(row["mjd_mid_utc"]) - 57388.5) / 365.25
    dec = data["dec"] + np.nan_to_num(data["pmdec"]) * years / 3.6e6
    ra = data["ra"] + np.nan_to_num(data["pmra"]) * years / (3.6e6 * np.cos(np.radians(dec)))
    xy = np.array([project(header, x, y) for x, y in zip(ra, dec)])
    radius = np.hypot(*(xy - [float(row["x"]), float(row["y"])]).T)
    return xy[(radius > 80) & (radius < 1500) & (xy[:, 0] < 2150)
              & (xy[:, 1] > -50) & (xy[:, 1] < 4700)]


def register(sm, offset, expected, center):
    median = np.median(sm)
    scatter = FLOOR * np.median(np.abs(sm - median))
    iy, ix = np.nonzero((sm > median + 8 * scatter) & (sm == maximum_filter(sm, 11)))
    inside = (ix > 45) & (ix < 2067) & (iy > 7) & (iy < sm.shape[0] - 8)
    x, y = ix[inside], iy[inside]

    # Subpixel peak from a parabola through the local maximum on each axis.
    def delta(a, b):
        left, mid, right = (sm[y + i * b, x + i * a] for i in [-1, 0, 1])
        return (right - left) / (2 * (2 * mid - left - right) + 1e-6)

    found = np.column_stack((x + 1 + delta(1, 0), y + 1 + offset + delta(0, 1)))
    shifts = (found[:, None, :] - expected[None, :, :]).reshape(-1, 2)
    bins = np.arange(-400, 401, 4)
    counts = np.histogram2d(*shifts.T, bins=bins)[0]
    index = np.unravel_index(gaussian_filter(counts, 1.3).argmax(), counts.shape)
    guess = expected + bins[np.array(index)] + 2
    tree = cKDTree(found)
    design = np.column_stack((expected - center, np.ones(len(expected))))
    for limit in [24, 16, 10, 7, 5, 4, 3]:
        distance, match = tree.query(guess)
        selected = np.where(distance < limit)[0]
        if len(selected) < 6:
            raise ValueError(f"Only {len(selected)} registration matches")
        matrix = np.linalg.lstsq(design[selected], found[match[selected]], rcond=None)[0]
        guess = design @ matrix
    residuals = np.linalg.norm(guess[selected] - found[match[selected]], axis=1)
    return matrix, len(selected), np.median(residuals) * SCALE


def transform(header, ra, dec):
    step = 1 / 3600
    factors = [step / np.cos(np.radians(dec)), step]
    center = project(header, ra, dec)
    axes = [project(header, *(np.array([ra, dec]) + v)) - center for v in np.diag(factors)]
    return center, np.array(axes)


def calibration(row):
    ext = int(row["ext"])
    header = list(headers(row["frame"]))[ext]
    ra, dec = float(row["ra_deg"]), float(row["dec_deg"])
    center, axes = transform(header, ra, dec)
    with fits.open(RAW / f"{row['frame']}-{ext}.fits") as hdus:
        image = hdus[-1].data
        assert hdus[-1].header["EXTNAME"] == row["ccd"]
        offset = 0 if center[1] < 2100 else len(image) - 2200
        sm = gaussian_filter(image[offset:offset + 2200], 2.5)
    matrix, count, residual = register(sm, offset, stars(row, header), center)
    x, y = matrix[2]
    edge = min(x - 33, 2080 - x, y - 1, 4612 - y)
    print(row["frame"], ext, count, round(residual, 3), round(x, 2), round(y, 2), round(edge, 2), flush=True)
    return sm, offset, matrix[2], axes @ matrix[:2], count, residual, edge


def normalize(sm, offset, center):
    # Subtract a spatially varying sky from medians in 64-pixel cells.
    x0 = 32
    grid = sm[:2112, x0:2080].reshape(33, 64, 32, 64)
    background = np.median(grid, axis=(1, 3))
    x, y = center - [1, offset + 1]
    left, top = max(x0 + 10, int(x) - 440), max(10, int(y) - 440)
    cut = sm[top:min(int(y) + 441, 2102), left:min(int(x) + 441, 2070)]
    iy, ix = np.indices(cut.shape)
    sky = map_coordinates(background, ((iy + top - 31.5) / 64, (ix + left - x0 - 31.5) / 64),
                          order=1, mode="nearest")
    signal = cut - sky
    ring = np.hypot(ix + left - x, iy + top - y)
    local = signal[(ring > 80) & (ring < 405)]
    level = np.median(local)
    mad = np.median(np.abs(local - level))
    return (signal - level) / (FLOOR * mad), np.array([x - left, y - top])


def sample(images, points):
    samples = []
    for data, center, matrix in images:
        coords = (points @ matrix + center)[..., ::-1]
        samples.append(map_coordinates(data, np.moveaxis(coords, -1, 0), order=1, cval=np.nan))
    return np.stack(samples)


def grid(radius):
    k = int(radius / 0.2)
    offsets = np.array(list(product(range(-k, k+1), repeat=2))) * 0.2
    return offsets[np.linalg.norm(offsets, axis=1) <= radius + 1e-8]


def field(rows, registration, results, values):
    science, reference, frames = [], [], []
    ra, dec = [], []
    field = rows[0]["field"]
    for row in rows:
        if row["role"] == "exclude":
            continue
        sm, offset, center, matrix, count, residual, edge = calibration(row)
        registration.writerow([field, row["frame"], row["ext"], count, f"{residual:.3f}",
                               f"{center[0]:.2f}", f"{center[1]:.2f}", f"{edge:.2f}"])
        if residual > 0.35 or edge < 20:
            continue
        cut, origin = normalize(sm, offset, center)
        if row["role"] == "static":
            reference.append((cut, origin, matrix))
        else:
            science.append((cut, origin, matrix))
            frames.append(row["frame"])
            ra.append(float(row["ra_deg"]))
            dec.append(float(row["dec_deg"]))
    if len(science) < 4 or len(reference) < 2:
        raise ValueError(f"{field} lacks qualifying exposures")
    radius = float(rows[0]["radius_as"])
    offsets = np.array([(0, 0)] + [p for p in product(range(-60, 61, 6), repeat=2) if p != (0, 0)])
    circle = grid(radius)
    trials = sample(science, offsets[:, None, :] + circle)
    inside = np.all(np.isfinite(trials), axis=(0, 2))
    peak = np.median(trials, axis=0).argmax(axis=1)
    scores = trials[:, np.arange(len(offsets)), peak]
    med = np.median(scores, axis=0)
    persistent = (scores >= 4).sum(axis=0)
    mid = 3600 * np.array([(np.mean(ra) - ra[0]) * np.cos(np.radians(dec[0])), np.mean(dec) - dec[0]])
    fixed = sample(reference, (offsets + circle[peak] + mid)[:, None, :] + grid(0.8))
    static = np.median(fixed, axis=0).max(axis=1)
    inside &= np.isfinite(static)
    if not inside[0]:
        raise ValueError(f"{field} outside the calibrated data")
    passed = (persistent >= 3) & (med >= 5) & (static < 4)
    for i in np.flatnonzero(inside):
        results.writerow([field, *offsets[i], *[f"{a:.1f}" for a in circle[peak[i]]],
                          f"{med[i]:.3f}", persistent[i], f"{static[i]:.3f}", int(passed[i])])
    for frame, score in zip(frames, scores[:, 0], strict=True):
        values.writerow([field, frame, f"{score:.3f}"])
    n = inside[1:].sum()
    beaten = (inside & passed & (med >= med[0]))[1:].sum()
    print("FIELD", field, "offset", circle[peak[0]], "scores", scores[:, 0],
          "median", med[0], "persistence", persistent[0], "static", static[0],
          "controls", n, "as high and pass", beaten, "pass",
          bool(passed[0] and n >= 60 and beaten / n <= 0.01))


def main():
    with (ROOT / "predictions.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    data = {name: io.StringIO() for name in ("registration.csv", "controls.csv", "scores.csv")}
    registration, results, values = (csv.writer(f, lineterminator="\n") for f in data.values())
    registration.writerow(["field", "frame", "ext", "stars", "median_error_as", "x", "y", "edge_px"])
    results.writerow(["field", "east", "north", "peak_east", "peak_north", "median", "persistent",
                      "static", "thresholds"])
    values.writerow(["field", "frame", "score"])
    for name in sorted({r["field"] for r in rows}):
        field([r for r in rows if r["field"] == name], registration, results, values)
    for filename, stream in data.items():
        path = ROOT / filename
        if "--check" in sys.argv:
            if path.read_text() != stream.getvalue():
                raise SystemExit(f"{filename} changed")
        else:
            path.write_text(stream.getvalue())


if __name__ == "__main__":
    main()
