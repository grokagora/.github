"""Measure the local astrometric, photometric and PSF calibration for each image."""

from dataclasses import dataclass
from pathlib import Path
import warnings

import numpy as np
from astropy.io import fits
from astropy.wcs import FITSFixedWarning, WCS
from scipy.ndimage import map_coordinates

from fetch import CACHE, image_path, read
from registration.measure import mad, profile

HERE = Path(__file__).resolve().parent
PIXEL = 0.262
N = 64
AXIS = (np.arange(N) - N // 2) * PIXEL
OFFSETS = np.stack(np.meshgrid(AXIS, AXIS), axis=-1)
RAD = np.linalg.norm(OFFSETS, axis=-1)
SHIFTS = np.array([(0, 0)] + [(x, y) for x in range(-56, 57, 8)
                              for y in range(-56, 57, 8) if x or y])


def stellar_fits(date, image, wcs, width, saturation, mjd, center, scale):
    stars = read(HERE.parent / "registration/.gaia" / f"{date}.csv")
    values = np.array([[s[k] for k in ("ra", "dec", "pmra", "pmdec")] for s in stars], float)
    values = values[values[:, 0].argsort()]
    cosdec = np.cos(np.radians(values[:, 1]))
    pm = values[:, 2:] / np.column_stack((cosdec, np.ones(len(values))))
    sky = values[:, :2] + pm * ((mjd - 57388.5) / (365.25 * 3.6e6))
    distance = np.linalg.norm((sky - center) * scale, axis=1)
    ext = np.array(image.shape[::-1])
    indices = np.flatnonzero((distance > 16) & (distance < 420))
    positions = np.array(wcs.world_to_pixel_values(*sky[indices].T)).T
    ids, measured, widths = [], [], []
    for i, xy in zip(indices, positions):
        if np.any(xy < 40) or np.any(xy > ext - 40):
            continue
        fit = profile(image, xy, width, saturation)
        if fit is not None:
            ids.append(i)
            measured.append(fit[0])
            widths.append(fit[1])
    if len(ids) < 8:
        raise ValueError(f"{date}: insufficient stars")
    measured, ids = np.array(measured), np.array(ids)
    obs = (np.array(wcs.pixel_to_world_values(*measured.T)).T - center) * scale
    target = (sky[ids] - center) * scale
    use = np.abs(np.array(widths) / np.median(widths) - 1) < 0.25
    design = np.column_stack((obs / 400, np.ones(len(obs))))
    for _ in range(10):
        if use.sum() < 8:
            raise ValueError(f"{date}: insufficient comparison stars after clipping")
        a = design[use]
        coef = np.linalg.lstsq(a, target[use] - obs[use], rcond=None)[0]
        errors = obs + design @ coef - target
        retain = np.linalg.norm(errors, axis=1) < np.clip(3.5 * mad(errors[use]), 0.08, 0.35)
        if retain[use].all():
            break
        use &= retain
    else:
        raise ValueError(f"{date}: clipping failed to converge")
    scatter = np.median(np.linalg.norm(errors[use], axis=1))
    return ids[use], measured[use], coef, scatter


def stamps(image, centers, jac):
    delta = OFFSETS @ jac
    ext = np.array(image.shape[::-1])
    pad = int(np.ceil(np.max(np.abs(delta)))) + 4
    result = np.full((len(centers), N, N), np.nan)
    for k, xy in enumerate(centers):
        a, b = np.round(xy).astype(int)
        if min(a, b, ext[0] - a - 1, ext[1] - b - 1) < pad:
            continue
        data = image[b-pad:b+pad+1, a-pad:a+pad+1]
        if not np.isfinite(data).all():
            continue
        coords = np.moveaxis((delta + (xy - [a, b]) + pad)[..., ::-1], -1, 0)
        result[k] = map_coordinates(data, coords, order=3, output=np.float64)
    return result


def star_model(ids, values, noise):
    valid = np.isfinite(values[:, 0, 0])
    ids, values = ids[valid], values[valid]
    values -= np.median(values[:, (RAD >= 5) & (RAD <= 7)], axis=1)[:, None, None]
    window = np.clip(4.5 - RAD, 0, 1)
    values *= window
    sums = values.sum(axis=(1, 2))
    peak = values[:, RAD < 0.5].max(axis=1)
    use = (sums > 0) & (peak > 10 * noise)
    ratio = sums / np.maximum(peak, noise)
    use &= np.abs(ratio / np.median(ratio[use]) - 1) < 0.35
    if use.sum() < 5:
        raise ValueError("Too few isolated stars for PSF")
    model = np.median(values[use] / sums[use, None, None], axis=0)
    return model / model.sum(), dict(zip(ids[use], sums[use]))


@dataclass
class Frame:
    name: str
    band: str
    mjd: float
    source: bool
    throughput: float
    noise: float
    scatter: float
    stars: dict
    psf: np.ndarray
    pixels: np.ndarray


def prepare(row, center, ps1=False):
    date, band = row["date"], row["band"]
    if ps1:
        name = f"ps1-{band}"
        image, header = fits.getdata(CACHE / f"{date}-{band}.fits", header=True)
        mjd, width, saturation, throughput = header["MJD-OBS"], 2.4, 35000, np.nan
    else:
        name = row["expnum"] + "-" + row["detector"]
        with fits.open(image_path(row)) as hdus:
            image, header = hdus[1].data, hdus[1].header
            throughput = 10 ** (0.4 * (hdus[0].header["MAGZERO"] - 22.5))
        mjd = float(row["mjd_mid"])
        width, saturation = float(row["fwhm_px"]) / 2.355, header["SATURATE"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FITSFixedWarning)
        wcs = WCS(header)
    scale = np.array([3600 * np.cos(np.radians(center[1])), 3600])
    ids, stars, coef, scatter = stellar_fits(date, image, wcs, width, saturation, mjd, center, scale)
    inv = np.linalg.inv(np.eye(2) + coef[:2] / 400)
    directions = np.vstack([np.zeros((1, 2)), np.eye(2), SHIFTS])
    sky = center + ((directions - coef[2]) @ inv) / scale
    coords = np.array(wcs.world_to_pixel_values(*sky.T)).T
    jac = coords[1:3] - coords[0]
    x, y = np.round(coords[0]).astype(int)
    patch = image[max(0, y-300):y+301, max(0, x-300):x+301]
    noise = mad(patch) / np.sqrt(abs(np.linalg.det(jac))) / PIXEL
    psf, flux = star_model(ids, stamps(image, stars, jac), noise)
    source = not ps1 and row["archive_file"][4:10] == date[2:].replace("-", "")
    return Frame(name, band, mjd, source, throughput, noise, scatter, flux, psf,
                 stamps(image, coords[3:], jac))


def calibrate(frames):
    # Median common-star fluxes absorb exposure-to-exposure throughput changes.
    comparison = {}
    for f in frames:
        if np.isfinite(f.throughput):
            for i, value in f.stars.items():
                comparison.setdefault(i, []).append(value / f.throughput)
    for f in frames:
        ratios = [value / np.median(comparison[i]) for i, value in f.stars.items() if i in comparison]
        if len(ratios) < 4:
            raise ValueError(f"{f.name}: only {len(ratios)} photometric standards")
        f.throughput = np.median(ratios)


def october_shift():
    rows = {r["band"]: r for r in read(HERE.parent / "predictions.csv")
            if r["utc_mid"].startswith("2025-10-27")}
    pos = {k: np.array([r["ra_deg"], r["dec_deg"]], float) for k, r in rows.items()}
    scale = np.array([3600 * np.cos(np.radians(pos["r"][1])), 3600])
    return (pos["g"] - pos["r"]) * scale


def load(date):
    predictions = [p for p in read(HERE.parent / "predictions.csv") if p["utc_mid"].startswith(date)]
    sky = np.array([[p["ra_deg"], p["dec_deg"]] for p in predictions], float)
    origin = (sky[0] + sky[-1]) / 2
    if date == "2025-10-27":
        origin = sky[-1]
    duration = 24 * (float(predictions[-1]["mjd_mid"]) - float(predictions[0]["mjd_mid"]))
    rate = np.zeros(2)
    if duration:
        rate = (sky[-1] - sky[0]) * [3600 * np.cos(np.radians(origin[1])), 3600] / duration
    rows = [r for r in read(HERE / "detectors.csv") if r["date"] == date]
    frames = [prepare(r, origin) for r in rows]
    refs = [r for r in read(HERE / "references.csv") if r["date"] == date and r["band"] != "z"]
    frames.extend(prepare(r, origin, True) for r in refs)
    for band in sorted(set(f.band for f in frames)):
        calibrate([f for f in frames if f.band == band])
    return rate, frames
