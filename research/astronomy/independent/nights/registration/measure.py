"""Secondary per-exposure Gaia registration and C024 astrometry."""

import argparse
import csv
import io
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
FIELDS = ("expnum utc_mid band flag stars loo_med_as reg_e_as reg_n_as psf_px peak fit_rms "
          "nearby ra_deg dec_deg east_as north_as radial_as header_as prior_as fit_e_as fit_n_as "
          "err_e_as err_n_as").split()


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def mad(a):
    return 1.4826 * np.nanmedian(np.abs(a - np.nanmedian(a)))


def profile(image, xy, width, saturation=None):
    star = saturation is not None
    x, y = np.round(xy).astype(int)
    pad = max(8, int(np.ceil(4 * width)))
    data = image[y-pad:y+pad+1, x-pad:x+pad+1].astype(float)
    if data.shape != (2*pad+1, 2*pad+1) or not np.isfinite(data).all():
        return None
    if star and data.max() >= saturation:
        return None
    j, i = np.mgrid[-pad:pad+1, -pad:pad+1]
    radius = np.hypot(i, j)
    edge = data[radius > 0.75 * pad]
    sky, noise = np.median(edge), mad(edge)
    height = data[radius <= 3].max() - sky
    if noise <= 0 or height <= 0:
        return None

    def residual(p):
        a, b, h, bg = p[:4]
        sigma = p[4] if star else width
        model = bg + h * np.exp(-0.5 * ((i - a)**2 + (j - b)**2) / sigma**2)
        return ((model - data) / noise).ravel()

    start = [0, 0, height, sky]
    lo, hi = [-5, -5, 0, -np.inf], [5, 5, np.inf, np.inf]
    if star:
        start.append(width)
        lo.append(width * 0.55)
        hi.append(width * 1.7)
    result = least_squares(residual, start, bounds=(lo, hi))
    if not result.success or result.active_mask.any() or result.x[2] <= 0:
        return None
    width = result.x[4] if star else width
    amp = result.x[2]
    if star and (amp < 8 * noise or amp > 35000 or np.linalg.norm(result.x[:2]) > 3.5):
        return None
    rms = np.sqrt(np.mean(result.fun**2))
    covariance = np.linalg.pinv(result.jac.T @ result.jac)[:2, :2] * max(1, rms)**2
    return result.x[:2] + [x, y], width, rms, covariance


def register(row, image, wcs, width, prediction, scale, saturation):
    stars = read(HERE / ".gaia" / (row["utc_mid"][:10] + ".csv"))
    values = np.array([[s[k] for k in ("ra", "dec", "pmra", "pmdec")] for s in stars], float)
    values = values[values[:, 0].argsort()]
    cosdec = np.cos(np.radians(values[:, 1]))
    years = (float(row["mjd_mid"]) - 57388.5) / 365.25
    sky = values[:, :2] + values[:, 2:] * years / 3.6e6 / np.column_stack((cosdec, np.ones(len(values))))
    distance = np.linalg.norm((sky - prediction) * scale, axis=1)
    ext = np.array(image.shape[::-1])
    measured, expected, widths = [], [], []
    for pos in sky[(distance > 16) & (distance < 420)]:
        xy = np.array(wcs.world_to_pixel_values(*pos))
        if np.any(xy < 20) or np.any(xy > ext - 20):
            continue
        fit = profile(image, xy, width, saturation)
        if fit is None:
            continue
        measured.append(wcs.pixel_to_world_values(*fit[0]))
        expected.append(pos)
        widths.append(fit[1])
    if len(widths) < 8:
        return None
    obs = (np.array(measured) - prediction) * scale
    target = (np.array(expected) - prediction) * scale
    widths = np.array(widths)
    active = np.abs(widths / np.median(widths) - 1) < 0.25
    design = np.column_stack((obs / 400, np.ones(len(obs))))
    for _ in range(6):
        if active.sum() < 8:
            return None
        a = design[active]
        coef = np.linalg.lstsq(a, target[active] - obs[active], rcond=None)[0]
        errors = obs + design @ coef - target
        radius = np.linalg.norm(errors, axis=1)
        keep = active & (radius < np.clip(3.5 * mad(errors[active]), 0.08, 0.35))
        if np.array_equal(keep, active):
            break
        active = keep
    else:
        return None
    leverage = (a * np.linalg.pinv(a).T).sum(axis=1)
    loo = errors[active] / (1 - leverage[:, None])
    scatter = np.sqrt(np.mean(loo**2, axis=0))
    return coef, np.median(widths[active]), int(active.sum()), np.median(np.linalg.norm(loo, axis=1)), scatter


def peak(image, offset, width, position):
    x, y = np.round(position).astype(int)
    h, w = image.shape
    if min(x, y, w-x, h-y) < 22:
        return None
    bottom, left = max(0, y-180), max(0, x-180)
    data = image[bottom:y+181, left:x+181].astype(float)
    smooth = gaussian_filter(data, width)
    j, i = np.indices(data.shape)
    ring = smooth[np.hypot(i + left - x, j + bottom - y) > 30]
    noise = mad(ring)
    if not np.isfinite(noise) or noise <= 0:
        return None
    j, i = np.mgrid[y-6:y+7, x-6:x+7]
    norm = np.linalg.norm(offset(i, j), axis=-1)
    score = (smooth[j-bottom, i-left] - np.nanmedian(ring)) / noise
    valid = (norm <= 1) & np.isfinite(score)
    if not valid.any():
        return None
    index = np.unravel_index(np.where(valid, score, -np.inf).argmax(), score.shape)
    pixel = np.array([i[index], j[index]])
    region = smooth[y-bottom-22:y-bottom+23, x-left-22:x-left+23]
    yy, xx = np.indices(region.shape)
    sep = np.hypot(xx + x - 22 - pixel[0], yy + y - 22 - pixel[1])
    other = (sep > 2.355 * width) & (sep <= 6 * width) & (region == maximum_filter(region, 5))
    nearby = bool(np.any(region[other] - np.nanmedian(ring) >= 5 * noise))
    return score[index], pixel, nearby


def measure(row, prior):
    path = HERE.parent / ".raw" / (row["expnum"] + ".fits")
    info = {key: row[key] for key in ("expnum", "utc_mid", "band")}
    with fits.open(path) as hdus:
        h = hdus[0].header
        ccd, = [ext for ext in hdus[1:] if str(ext.header.get("CCDNUM")) == row["ccdnum"]]
        mid = h["MJD-OBS"] + h["EXPTIME"] / 172800
        if (str(h["EXPNUM"]) != row["expnum"] or abs(mid - float(row["mjd_mid"])) > 1 / 86400
                or h["FILTER"].split()[0] != row["band"] or h["EXPTIME"] != float(row["seconds"])):
            raise ValueError(f"Incorrect exposure {path.name}")
        image = ccd.data.astype(float)
        wcs = WCS(ccd.header)
        saturation = ccd.header["SATURATE"]
    predicted = np.array([row["ra_deg"], row["dec_deg"]], float)
    scale = 3600 * np.array([np.cos(np.radians(predicted[1])), 1.0])
    result = register(row, image, wcs, float(row["fwhm_px"]) / 2.355, predicted, scale, saturation)
    if result is None:
        return dict(info, flag="registration")
    coef, width, count, median, scatter = result
    info.update(stars=count, loo_med_as=median, reg_e_as=scatter[0], reg_n_as=scatter[1], psf_px=width)
    if median > 0.35:
        return dict(info, flag="registration")

    def offset(x, y):
        raw = (np.stack(wcs.pixel_to_world_values(x, y), axis=-1) - predicted) * scale
        return raw + raw @ coef[:2] / 400 + coef[2]

    center = wcs.world_to_pixel_values(*(predicted - coef[2] / scale))
    found = peak(image, offset, width, center)
    if found is None:
        return dict(info, flag="edge")
    score, pixel, nearby = found
    info.update(peak=score, nearby=int(nearby))
    fit = profile(image, pixel, width)
    if fit is None:
        return dict(info, flag="unstable")
    xy, _, rms, covariance = fit
    delta = offset(*xy)
    sky = predicted + delta / scale
    raw = np.array(wcs.pixel_to_world_values(*xy))
    radial = np.linalg.norm(delta)
    previous = np.linalg.norm((sky - prior) * scale)
    deriv = np.array([offset(*(xy + step)) - delta for step in np.eye(2)])
    noise = np.sqrt(np.diag(deriv.T @ covariance @ deriv))
    errors = np.hypot(scatter, noise)
    flags = [code for code, fail in [("weak", score < 5), ("outside", radial > 1),
                                     ("poor_psf", rms > 2.5)] if fail]
    return dict(info, flag="|".join(flags) or "measured", fit_rms=rms,
                ra_deg=sky[0], dec_deg=sky[1], east_as=delta[0], north_as=delta[1],
                radial_as=radial, header_as=np.linalg.norm((raw - predicted) * scale),
                prior_as=previous, fit_e_as=noise[0], fit_n_as=noise[1],
                err_e_as=errors[0], err_n_as=errors[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    prior = {r["expnum"]: np.array([r["ra_deg"], r["dec_deg"]], float)
             for r in read(HERE.parents[1] / "c024/coverage.csv")}
    stream = io.StringIO()
    table = csv.writer(stream, lineterminator="\n")
    table.writerow(FIELDS)
    for row in read(HERE.parent / "predictions.csv"):
        values = measure(row, prior[row["expnum"]])
        line = []
        for key in FIELDS:
            value = values.get(key, "")
            if isinstance(value, float):
                value = f"{value:.9f}" if key.endswith("_deg") else f"{value:.4f}"
            line.append(value)
        table.writerow(line)
    if args.check:
        if stream.getvalue() != (HERE / "astrometry.csv").read_text():
            raise SystemExit("Astrometry changed")
    else:
        print(stream.getvalue(), end="")


if __name__ == "__main__":
    main()
