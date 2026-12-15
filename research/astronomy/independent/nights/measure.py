"""Measure the 17 forecast nights and all 224 shifted paths on each date."""

import argparse
import csv
import io
import warnings
from itertools import groupby, product

import numpy as np
from astropy.io import fits
from astropy.wcs import FITSFixedWarning, WCS
from astropy.wcs.utils import proj_plane_pixel_scales
from scipy.ndimage import gaussian_filter, map_coordinates

from fetch import verify
from forecast import HERE, load

filtered = load('ps1/measure.py').filtered
CACHE = HERE / '.raw'
SHIFTS = np.array(list(product(range(-56, 57, 8), repeat=2)))
TARGET = len(SHIFTS) // 2


def records(filename):
    with (HERE / filename).open() as stream:
        return list(csv.DictReader(stream))


def transform(header):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', FITSFixedWarning)
        return WCS(header).celestial


def sky(row, east, north):
    ra, dec = float(row['ra_deg']), float(row['dec_deg'])
    return ra + east / (3600 * np.cos(np.radians(dec))), dec + north / 3600


def ellipse(row):
    major = 3 * float(row['major_arcsec']) + 0.6
    minor = 3 * float(row['minor_arcsec']) + 0.6
    e, n = float(row['axis_east']), float(row['axis_north'])
    width = int(np.ceil(10 * major))
    line = np.arange(-width, width + 1) / 10
    x, y = np.meshgrid(line, line)
    inside = ((x * e + y * n) / major)**2 + ((y * e - x * n) / minor)**2 <= 1
    return x[inside], y[inside]


def decam(row):
    path = CACHE / (row['expnum'] + '.fits')
    with fits.open(path) as hdus:
        ccd = hdus[1]
        wcs = transform(ccd.header)
        x, y = wcs.world_to_pixel_values(*sky(row, 0, 0))
        dx, dy = 120 / (proj_plane_pixel_scales(wcs) * 3600)
        x0, y0 = max(0, int(np.ceil(x - dx))), max(0, int(np.ceil(y - dy)))
        data = ccd.data[y0:int(y + dy) + 1, x0:int(x + dx) + 1].astype(float)
        fwhm = float(row['fwhm_px'])
        if abs(ccd.header['FWHM'] - fwhm) > 0.00001:
            raise ValueError(f'FWHM mismatch in {path.name}')
    valid = np.isfinite(data)
    sigma = fwhm / 2.355
    support = gaussian_filter(valid.astype(float), sigma, mode='constant')
    signal = gaussian_filter(np.where(valid, data, 0), sigma, mode='constant')
    usable = valid & (support >= 0.95)
    values = signal / np.maximum(support, 0.01)
    centered = values - np.median(values[usable])
    noise = 1.4826 * np.median(np.abs(centered[usable]))
    if not np.isfinite(noise) or noise <= 0:
        raise ValueError(f'Unusable image {path.name}')
    scores = np.where(usable, centered / noise, np.nan)

    def sample(east, north):
        px, py = wcs.world_to_pixel_values(*sky(row, east, north))
        return map_coordinates(scores, [py - y0, px - x0], order=1, mode='constant', cval=np.nan)

    return sample


def reference(date, band, positions, cache=CACHE):
    data, header = fits.getdata(cache / 'ps1' / f'{date}-{band}.fits', header=True)
    if header['FPA.FILTER'].split('.')[0] != band:
        raise ValueError(f'Wrong reference filter for {date}')
    values = filtered(data)
    if values is None:
        return np.full(positions.shape[1:], np.nan), np.zeros(positions.shape[1:], dtype=bool)
    wcs = transform(header)
    x, y = wcs.world_to_pixel_values(*positions)
    dx, dy = proj_plane_pixel_scales(wcs) * 3600
    # Require the entire one-arcsecond disk for coverage. A visible source in
    # a partially masked band still counts against the track.
    i, j = np.mgrid[-5:6, -5:6].reshape(2, -1)
    px = np.rint(x).astype(int)[..., None] + i
    py = np.rint(y).astype(int)[..., None] + j
    disk = ((px - x[..., None]) * dx)**2 + ((py - y[..., None]) * dy)**2 <= 1
    on_chip = (px >= 0) & (py >= 0) & (px < values.shape[1]) & (py < values.shape[0])
    pixels = np.full(px.shape, np.nan)
    pixels[on_chip] = values[py[on_chip], px[on_chip]]
    peak = np.max(np.where(disk & np.isfinite(pixels), pixels, -np.inf), axis=-1)
    complete = np.all(~disk | np.isfinite(pixels), axis=-1)
    return peak, complete


def number(value):
    return f'{value:.6f}' if np.isfinite(value) else ''


def measure(date, rows):
    x, y = ellipse(rows[0])
    east = SHIFTS[:, 0, None] + x
    north = SHIFTS[:, 1, None] + y
    scores = np.array([decam(row)(east, north) for row in rows])
    total = scores.sum(axis=0) / np.sqrt(len(rows))
    count = np.isfinite(total).sum(axis=1)
    best = np.where(np.isfinite(total), total, -np.inf).argmax(axis=1)
    pick = np.arange(len(SHIFTS)), best
    joint = total[pick]
    peaks = scores[:, *pick]
    hits = (peaks >= 3).sum(axis=0)
    positions = np.array([sky(r, east[pick], north[pick]) for r in rows]).transpose(1, 0, 2)
    bands = [reference(date, b, positions) for b in 'riz']
    coverage = np.sum([valid for _, valid in bands], axis=0).min(axis=0)
    static = np.array([peak.max(axis=0) for peak, _ in bands])
    veto = static.max(axis=0) >= 5
    usable = (count >= 0.9 * len(x)) & (coverage >= 2)
    sufficient = (len(rows) == 1) | (hits >= max(2, (len(rows) + 1) // 2))
    passed = usable & (joint >= 6) & sufficient & ~veto
    trials = []
    for k, (de, dn) in enumerate(SHIFTS):
        trials.append(dict(date=date, shift_e=de, shift_n=dn, grid=len(x), valid=count[k],
                           offset_e=x[best[k]] if count[k] else '', offset_n=y[best[k]] if count[k] else '',
                           score=number(joint[k]), hits=hits[k], ref_bands=coverage[k] if count[k] else 0,
                           **{b: number(p[k]) if count[k] else '' for b, p in zip('riz', static)},
                           veto=int(veto[k] and count[k] > 0), usable=int(usable[k]), passed=int(passed[k])))
    k = TARGET
    control = np.arange(len(SHIFTS)) != k
    n = (control & usable).sum()
    strong = (control & passed & (joint >= joint[k])).sum()
    reasons = []
    if not usable[k] or n < 60:
        reasons.append('coverage')
    if joint[k] < 6:
        reasons.append('weak')
    if not sufficient[k]:
        reasons.append('frames')
    if veto[k]:
        reasons.append('fixed')
    if strong > n * 0.05:
        reasons.append('controls')
    summary = dict(date=date, frames=len(rows), score=number(joint[k]), hits=hits[k],
                   offset_e=x[best[k]], offset_n=y[best[k]], ps1_max=number(static[:, k].max()),
                   usable=n, passed=(control & passed).sum(), as_strong=strong,
                   result='+'.join(reasons) or 'supported')
    frames = [dict(date=date, expnum=r['expnum'], band=r['band'], score=number(peaks[i, k]),
                   ra=f'{positions[0, i, k]:.9f}', dec=f'{positions[1, i, k]:.9f}',
                   **{b: number(p[i, k]) for b, (p, _) in zip('riz', bands)})
              for i, r in enumerate(rows)]
    return summary, frames, trials


def save(name, rows, check):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    path = HERE / name
    if check:
        if path.read_text() != stream.getvalue():
            raise SystemExit(f'{name} changed')
    else:
        path.write_text(stream.getvalue())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    archive = {r['expnum']: r for r in records('archive.csv')}
    nights, frames, trials = [], [], []
    for date, group in groupby(records('predictions.csv'), lambda r: r['utc_mid'][:10]):
        rows = list(group)
        for row in rows:
            verify(archive[row['expnum']], CACHE / (row['expnum'] + '.fits'))
        summary, images, paths = measure(date, rows)
        print(date, summary['score'], summary['result'], flush=True)
        nights.append(summary)
        frames.extend(images)
        trials.extend(paths)
    save('nights.csv', nights, args.check)
    save('frames.csv', frames, args.check)
    save('trials.csv', trials, args.check)
