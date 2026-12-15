"""Run the frozen Pan-STARRS cross-night test on PS1 warp cutouts."""

import argparse
import csv
import io
import subprocess
from collections import defaultdict
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, map_coordinates

HERE = Path(__file__).parent
ACROSS = np.r_[0, -np.arange(3, 23), np.arange(3, 23)]
ALONG = np.arange(-30, 31) / 10


def cutout(row, cache, fetch):
    name = row['filename']
    path = cache / name
    if not path.exists() and fetch:
        cell, subcell = name.split('.')[3:5]
        file = f'/rings.v3.skycell/{cell}/{subcell}/{name}'
        url = ('https://ps1images.stsci.edu/cgi-bin/fitscut.cgi'
               f'?red={file}&ra={row["ra"]}&dec={row["dec"]}&size=512&format=fits')
        data = subprocess.check_output(['curl', '-fsSL', '--max-time', '90', '--retry', '2', url])
        with fits.open(io.BytesIO(data)) as hdus:
            if hdus[0].data.shape != (512, 512):
                raise ValueError(f'Bad cutout for {name}')
        path.write_bytes(data)
    return fits.getdata(path, header=True)


def filtered(image):
    valid = np.isfinite(image)
    if valid.mean() < 0.1:
        return None
    data = np.where(valid, image, 0).astype(float)

    def smooth(width):
        weight = gaussian_filter(valid.astype(float), width, mode='constant')
        total = gaussian_filter(data, width, mode='constant')
        return total / np.maximum(weight, 0.01), weight

    peak, coverage = smooth(2.4)
    sky, support = smooth(9.6)
    ok = valid & (coverage > 0.95) & (support > 0.8)
    if ok.sum() < 10000:
        return None
    values = peak - sky
    centered = values - np.median(values[ok])
    scale = 1.4826 * np.median(np.abs(centered[ok]))
    if scale <= 0:
        return None
    return np.where(ok, centered / scale, np.nan)


def measure(row, cache, fetch):
    image, header = cutout(row, cache, fetch)
    values = filtered(image)
    if values is None:
        return np.full((len(ACROSS), len(ALONG)), np.nan)
    wcs = WCS(header)
    ra, dec = float(row['ra']), float(row['dec'])
    east, north = float(row['east']), float(row['north'])
    along = ALONG * float(row['major'])
    x = east * along - north * ACROSS[:, None]
    y = north * along + east * ACROSS[:, None]
    i, j = wcs.world_to_pixel_values(ra + x / (3600 * np.cos(np.radians(dec))), dec + y / 3600)
    scores = map_coordinates(values, [j, i], order=1, mode='constant', cval=np.nan)
    keep = np.isfinite(scores[0]) & (np.isfinite(scores[1:]).sum(axis=0) >= 20)
    scores[:, ~keep] = np.nan
    return scores.clip(-4, 4)


def average(values):
    count = np.isfinite(values).sum(axis=0)
    return np.nansum(values, axis=0) / np.where(count, count, np.nan)


def report(name, nights, tracks, daily):
    values = np.array([average(sample) for sample in nights.values()])
    count = np.isfinite(values).sum(axis=0)
    scores = average(values)
    eligible = (count >= 8) & (2 * count >= count.max(axis=1, keepdims=True))
    scores[~eligible] = np.nan
    for i, shift in enumerate(ACROSS):
        if not eligible[i].any():
            tracks.writerow([name, shift, '', '', '', ''])
            continue
        j = np.nanargmax(scores[i])
        signal = values[:, i, j]
        tracks.writerow([name, shift, ALONG[j], count[i, j], f'{scores[i, j]:.5f}', (signal > 2).sum()])
        if i:
            continue
        for day, samples in nights.items():
            samples = np.array(samples)[:, i, j]
            good = samples[np.isfinite(samples)]
            daily.writerow([name, day, len(samples), len(good), f'{good.mean():.5f}' if len(good) else ''])
        rivals = np.nanmax(scores[1:], axis=1)
        print(name, 'best', ALONG[j], scores[i, j], 'controls >= center',
              (rivals >= scores[i, j]).sum(), 'of', np.isfinite(rivals).sum(),
              'nights > 2', (signal > 2).sum(), 'of', count[i, j])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    by_day = defaultdict(lambda: defaultdict(list))
    with (HERE / 'predictions.csv').open() as f:
        for row in csv.DictReader(f):
            day = int(float(row['mjd']))
            by_day[row['candidate']][day].append(measure(row, args.cache, args.fetch))

    results, nights = io.StringIO(), io.StringIO()
    tracks, daily = (csv.writer(f, lineterminator='\n') for f in (results, nights))
    tracks.writerow(['candidate', 'cross_arcsec', 'along_sigma', 'nights', 'score', 'above_two'])
    daily.writerow(['candidate', 'mjd_day', 'frames', 'used', 'central_score'])
    for name, days in by_day.items():
        report(name, days, tracks, daily)
    for filename, data in [('tracks.csv', results), ('nights.csv', nights)]:
        path = HERE / filename
        if args.check:
            if path.read_text() != data.getvalue():
                raise SystemExit(f'Changed results in {filename}')
        else:
            path.write_text(data.getvalue())


if __name__ == '__main__':
    main()
