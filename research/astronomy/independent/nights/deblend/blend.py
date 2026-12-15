"""Exploratory two-source fit for the October field with independent i-band templates."""

from dataclasses import replace

import numpy as np
from scipy import fft
from scipy.ndimage import gaussian_filter, map_coordinates

from contrast import CENTERS, ZERO
from frames import HERE, N, PIXEL, october_shift, read
from model import Model

TARGET = np.array([0])


def update():
    residual = [r for r in read(HERE.parent / "residuals/holdouts.csv")
                if r["held_out"] == "2025-10-27" and r["model"] == "nominal"]
    old, updated = (next(r for r in residual if r["added"] == key)
                    for key in ["neither", "2025-09-30"])
    return np.array([float(old[k]) - float(updated[k]) for k in ("east", "north")])


def broaden(frame, width):
    return replace(frame, psf=gaussian_filter(frame.psf, width / PIXEL))


def location(sources):
    model = Model(sources, [], TARGET, subtract=False)
    score, xy = model.grid(model.maps, ZERO[None, :], CENTERS)
    return score[0, 0], xy[0, 0]


def fit(source, width, stationary, test):
    old = broaden(source, width)
    models = [Model([f], [], TARGET, subtract=False) for f in (old, source)]
    z0, z1 = [m.score(m.maps[0], xy, ZERO)[0] for m, xy in zip(models, [stationary, test])]
    a, b = [m.psf[0] for m in models]
    cc = fft.fftshift(fft.ifft2(a.conj() * b).real)
    # a describes the old source, b the hypothesized additional source.
    shift = (stationary - test)[::-1] / PIXEL + N // 2
    rho = map_coordinates(cc, shift[:, None], order=3)[0] / np.sqrt(models[0].norm0 * models[1].norm0)
    z = (z1 - rho * z0) / np.sqrt(1 - rho**2)
    amplitude = z / np.sqrt((1 - rho**2) * models[1].norm0)
    old_amp = (z0 - rho*z1) / ((1 - rho**2) * np.sqrt(models[0].norm0))
    return z, amplitude, old_amp, z0**2 + z**2


def shape_test(data):
    g_offset, shift = october_shift(), update()
    reference = [f for f in data if f.band == "i" and not f.name.startswith("ps1")]
    science = {f.band: f for f in data if f.source}
    for width in (0., 0.2, 0.4):
        score, center = location([broaden(f, width) for f in reference])
        for dx in (0., 0.10, -0.10):
            stationary = center + [dx, -dx]
            for label, delta in [("original", ZERO), ("september", shift)]:
                row = dict(width=width, old_i_score=score, center_e=center[0], center_n=center[1],
                           shift_e=dx, shift_n=-dx, orbit=label)
                for band in ("g", "r"):
                    xy = delta + (g_offset if band == "g" else ZERO)
                    result = fit(science[band], width, stationary, xy)
                    for key, value in zip(["extra_score", "extra_flux", "old_flux", "gain"], result):
                        row[f"{band}_{key}"] = value
                yield row


def positions(data):
    for frame in data:
        score, xy = location([frame])
        yield dict(image=frame.name, band=frame.band, mjd=frame.mjd, peak=score,
                   east=xy[0], north=xy[1])
    for band in ("i", "r"):
        frames = [f for f in data if f.band == band and not f.source and not f.name.startswith("ps1")]
        score, xy = location(frames)
        yield dict(image=f"combined_{band}", band=band, mjd="", peak=score, east=xy[0], north=xy[1])
