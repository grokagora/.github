"""Measure the two ESA image sequences and all shifted tracks."""

import csv
from itertools import product
import io
import sys

from astropy.io import fits
from astropy.time import Time
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter
from scipy.signal import fftconvolve
from scipy.spatial import cKDTree

from fetch import HERE, RAW


def kernel(h):
    if h["TRACKING"] == "SIDEREAL":
        rate = np.zeros(2)
        sigma = 1.0
    else:
        matrix = [[h[f"CD{i}_{j}"] for j in (1, 2)] for i in (1, 2)]
        rate = np.linalg.solve(matrix, [h["RATRACK"], h["DECTRACK"]]) * h["EXPTIME"] / 216000
        sigma = 1.2
    y, x = np.mgrid[-11:12, -11:12]
    psf = np.zeros_like(y, float)
    for dx, dy in np.linspace(-0.5, 0.5, 51)[:, None] * rate:
        psf += np.exp(-0.5 * ((x - dx)**2 + (y - dy)**2) / sigma**2)
    return psf / psf.sum()


def smooth(data, h):
    use = np.isfinite(data) & (data > 0) & (data < 64000)
    psf = kernel(h)
    weight = fftconvolve(use, psf, mode="same")
    sm = fftconvolve(np.where(use, data, 0.0), psf, mode="same")
    return np.divide(sm, weight, out=np.full_like(sm, np.nan), where=weight >= 0.95)


def project(sky, center):
    a, d = np.radians(sky).T
    ra, dec = np.radians(center)
    north = np.sin(d) * np.cos(dec) - np.cos(d) * np.sin(dec) * np.cos(a - ra)
    east = np.cos(d) * np.sin(a - ra)
    div = np.sin(d) * np.sin(dec) + np.cos(d) * np.cos(dec) * np.cos(a - ra)
    return np.degrees(np.stack((east / div, north / div), axis=-1)) * 3600


def stars(row, center):
    cat = np.genfromtxt(RAW / (row["image"][:3] + ".csv"), delimiter=",", names=True)
    order = np.argsort(cat["phot_g_mean_mag"])
    cat = cat[order]
    years = (float(row["mjd_mid"]) - 57388.5) / 365.25
    ra = cat["ra"] + years * cat["pmra"] / (3.6e6 * np.cos(np.radians(cat["dec"])))
    dec = cat["dec"] + years * cat["pmdec"] / 3.6e6
    target = np.array([row["ra_deg"], row["dec_deg"]], float)
    sky = np.column_stack((ra, dec))
    mask = np.linalg.norm(project(sky, target), axis=1) > 15
    return project(sky[mask], center)


def peaks(image):
    fill = np.nanmedian(image)
    residual = np.nan_to_num(image, nan=fill)
    residual -= gaussian_filter(residual, 10)
    std = 1.4826 * np.median(np.abs(residual))
    y, x = np.nonzero((residual > 6 * std) & (residual == maximum_filter(residual, 11)))
    w, h = image.shape[::-1]
    sel = (x > 12) & (y > 12) & (x < w-12) & (y < h-12)
    order = np.argsort(-residual[y[sel], x[sel]])[:1200]
    x, y = x[sel][order], y[sel][order]
    dy, dx = np.mgrid[-8:9, -8:9]
    patches = image[y[:, None, None] + dy, x[:, None, None] + dx]
    sky = np.median(patches[:, np.hypot(dx, dy) >= 7], axis=1)
    weights = np.maximum(0, patches - sky[:, None, None]) * (np.hypot(dx, dy) < 7)
    weights /= weights.sum(axis=(1, 2), keepdims=True)
    xy = np.column_stack((x + (weights * dx).sum(axis=(1, 2)), y + (weights * dy).sum(axis=(1, 2))))
    return xy[np.isfinite(xy).all(axis=1)]


def triangles(points):
    neighbors = cKDTree(points).query(points, k=10)[1]
    i, j = np.triu_indices(9, 1)
    ids = np.stack((np.broadcast_to(neighbors[:, :1], (len(points), len(i))),
                    neighbors[:, i+1], neighbors[:, j+1]), axis=-1).reshape(-1, 3)
    tri = points[np.unique(np.sort(ids, axis=1), axis=0)]
    lengths = np.linalg.norm(np.roll(tri, 1, axis=1) - np.roll(tri, 2, axis=1), axis=2)
    tri = tri[np.arange(len(tri))[:, None], np.argsort(lengths, axis=1)]
    a, b, c = np.sort(lengths, axis=1).T
    use = (a > 60) & (a + b > c * 1.12)
    return tri[use], np.column_stack((a / c, b / c))[use]


def initial(h, uv, xy):
    if "CD1_1" in h:
        linear = np.array([[h[f"CD{i}_{j}"] for j in (1, 2)] for i in (1, 2)]) * 3600
        return uv @ np.linalg.inv(linear).T + [h["CRPIX1"] - 1, h["CRPIX2"] - 1]
    # At OGS the text header gives an approximate pointing, without a plate solution.
    tree = cKDTree(xy)
    best = 0
    for n in (100, 250, 450):
        images, shapes = triangles(xy[:n])
        sky, expected = triangles(uv[:2*n])
        distances, matches = cKDTree(expected).query(shapes)
        for i in np.argsort(distances)[:1400]:
            transform = np.linalg.solve(np.column_stack((sky[matches[i]], np.ones(3))), images[i])
            scale = 1 / np.sqrt(abs(np.linalg.det(transform[:2])))
            if not 0.6 < scale < 2:
                continue
            trial = uv[:250] @ transform[:2] + transform[2]
            score = np.sum(tree.query(trial, distance_upper_bound=5)[0] < 5)
            if score > best:
                best = score
                solution = transform
        if best >= 40:
            return uv @ solution[:2] + solution[2]
    raise ValueError("No matching star triangle solution")


def basis(plane):
    x, y = plane.T / 1000
    return np.column_stack((np.ones_like(x), x, y, x*x, x*y, y*y, x**3, x*x*y, x*y*y, y**3))


def calibrate(row, h, sm):
    center = [h["CRVAL1"], h["CRVAL2"]] if "CRVAL1" in h else [h["RA"], h["DEC"]]
    uv = stars(row, center)
    xy = peaks(sm)
    tree = cKDTree(xy)
    guess = initial(h, uv, xy)
    design = basis(uv)
    for radius in (12, 6, 3, 2, 1.5, 1):
        dist, ids = tree.query(guess, distance_upper_bound=radius)
        order = np.argsort(dist[dist < radius])
        candidates = np.flatnonzero(dist < radius)[order]
        _, unique = np.unique(ids[candidates], return_index=True)
        use = candidates[unique]
        if len(use) < 12:
            raise ValueError("Insufficient calibration stars")
        coeff = np.linalg.lstsq(design[use], xy[ids[use]], rcond=None)[0]
        guess = design @ coeff
    scale = 1000 / np.sqrt(abs(np.linalg.det(coeff[1:3])))
    errors = np.linalg.norm(guess[use] - xy[ids[use]], axis=1) * scale
    target = np.array([row["ra_deg"], row["dec_deg"]], float)
    offsets = np.diag([1 / np.cos(np.radians(target[1])), 1.0]) / 3600
    grid = np.vstack((target, target + offsets))
    pix = basis(project(grid, center)) @ coeff
    return len(use), scale, np.median(errors), pix[0], pix[1:] - pix[0]


def frame(row, log):
    name = row["image"]
    data, h = fits.getdata(RAW / name, header=True)
    date = h["DATE-OBS"]
    if "T" not in date:
        date += "T" + h["TIME-OBS"]
    mid = Time(date, format="isot", scale="utc").mjd + h["EXPTIME"] / 172800
    if abs(mid - float(row["mjd_mid"])) > 1e-8 or h["EXPTIME"] != float(row["seconds"]):
        raise ValueError(f"Exposure mismatch for {name}")
    sm = smooth(data.astype(float), h)
    count, scale, median, center, matrix = calibrate(row, h, sm)
    x, y = center
    edge = min(x, y, sm.shape[1] - 1 - x, sm.shape[0] - 1 - y)
    log.writerow([name, count, *[f"{a:.4f}" for a in (scale, median, x+1, y+1, edge)]])
    print(name, count, round(scale, 3), round(median, 3), round(edge, 2), file=sys.stderr, flush=True)
    if edge < 0 or median > 0.6:
        return None
    size = int(round(150 / scale))
    i, j = np.round(center).astype(int)
    patch = sm[max(j-size, 0):j+size+1, max(i-size, 0):i+size+1]
    level = np.nanmedian(patch)
    noise = 1.4826 * np.nanmedian(np.abs(patch - level))
    return (sm - level) / noise, center, matrix


def night(date, rows, log, table):
    frames = [frame(row, log) for row in rows]
    shifts = np.array(list(product(range(-96, 97, 12), repeat=2)))
    if any(f is None for f in frames):
        for east, north in shifts:
            table.writerow([date, east, north, "", "", "0.000", *[""] * 5, "missing"])
        return
    radius = float(rows[0]["radius_as"])
    grid = np.array(list(product(range(-10, 11), repeat=2))) * 0.4
    grid = grid[np.linalg.norm(grid, axis=1) <= radius + 1e-9]
    offsets = shifts[:, None, :] + grid
    samples = []
    for image, pixel, matrix in frames:
        coords = (offsets @ matrix + pixel)[..., ::-1]
        samples.append(map_coordinates(image, np.moveaxis(coords, -1, 0), order=1, cval=np.nan))
    scores = np.stack(samples, axis=-1)
    total = scores.sum(axis=2) / 2
    for (east, north), values, joint in zip(shifts, scores, total, strict=True):
        coverage = float(np.mean(np.isfinite(joint)))
        if coverage < 0.9:
            table.writerow([date, east, north, "", "", f"{coverage:.4f}", *[""] * 5, "missing"])
            continue
        i = np.nanargmax(joint)
        dx, dy = grid[i]
        flag = "bright" if joint[i] >= 6 and (values[i] >= 3).sum() >= 2 else "weak"
        table.writerow([date, east, north, f"{dx:.1f}", f"{dy:.1f}", f"{coverage:.4f}",
                        f"{joint[i]:.4f}", *[f"{v:.4f}" for v in values[i]], flag])


def main():
    with (HERE / "predictions.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    data = {"registration.csv": io.StringIO(), "trials.csv": io.StringIO()}
    log, trials = [csv.writer(f, lineterminator="\n") for f in data.values()]
    log.writerow("image stars scale_as_px median_as x y edge_px".split())
    trials.writerow("date east north dx dy coverage score s1 s2 s3 s4 flag".split())
    for date in sorted({r["utc_mid"][:10] for r in rows}):
        night(date, [r for r in rows if r["utc_mid"].startswith(date)], log, trials)
    for name, stream in data.items():
        path = HERE / name
        if "--check" in sys.argv:
            if path.read_text() != stream.getvalue():
                raise SystemExit(f"{name} changed")
        else:
            path.write_text(stream.getvalue())


if __name__ == "__main__":
    main()
