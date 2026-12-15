"""Look for persistent sources and reverse the motion on each selected night."""

import argparse
import csv
import importlib.util
import io
import subprocess
from collections import defaultdict
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('measure', HERE / 'measure.py')
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)


def read(name):
    with (HERE / name).open() as stream:
        return list(csv.DictReader(stream))


def reference(row, cache, fetch):
    fname = row['filename']
    path = cache / f'{row["candidate"]}-{row["night"]}-{fname}'
    if fetch and not path.exists():
        cell, subcell = fname.split('.')[3:5]
        file = f'/rings.v3.skycell/{cell}/{subcell}/{fname}'
        url = ('https://ps1images.stsci.edu/cgi-bin/fitscut.cgi'
               f'?red={file}&ra={row["ra"]}&dec={row["dec"]}&size=160&format=fits')
        data = subprocess.check_output(['curl', '-fsSL', '--max-time', '90', '--retry', '2', url])
        with fits.open(io.BytesIO(data)) as hdus:
            if hdus[0].data.shape != (160, 160):
                raise ValueError(f'Bad reference image for {fname}')
        path.write_bytes(data)
    return path


def sample(path, coords):
    image, header = fits.getdata(path, header=True)
    values = measure.filtered(image)
    if values is None:
        return np.full(len(coords), np.nan)
    i, j = WCS(header).world_to_pixel_values(*np.array(coords).T)
    return map_coordinates(values, [j, i], order=1, mode='constant', cval=np.nan).clip(-4, 4)


def location(row, shift):
    ra, dec = float(row['ra']), float(row['dec'])
    offset = shift * float(row['major']) / 3600
    return (ra + offset * float(row['east']) / np.cos(np.radians(dec)),
            dec + offset * float(row['north']))


def fmt(x):
    return f'{x:.4f}' if np.isfinite(x) else ''


def compare(cache, fetch):
    shifts = {r['candidate']: float(r['along_sigma']) for r in read('tracks.csv') if r['cross_arcsec'] == '0'}
    refs = defaultdict(list)
    for r in read('references.csv'):
        refs[r['candidate'], int(r['night'])].append(reference(r, cache / 'refs', fetch))
    groups = defaultdict(list)
    for row in read('predictions.csv'):
        name, day = row['candidate'], int(float(row['mjd']))
        if (name, day) not in refs:
            continue
        j = np.argmin(abs(measure.ALONG - shifts[name]))
        if np.isfinite(measure.measure(row, cache / 'raw', False)[0, j]):
            groups[name, day].append((cache / 'raw' / row['filename'], location(row, shifts[name])))

    out = io.StringIO()
    table = csv.writer(out, lineterminator='\n')
    table.writerow(['candidate', 'mjd_day', 'used', 'moving', 'reverse', 'span_arcsec',
                    'comparison_nights', 'median', 'above_three', 'status'])
    for (name, day), images in groups.items():
        paths, coords = zip(*images)
        moving, reverse = [], []
        for path, coord, flipped in zip(paths, coords, coords[::-1], strict=True):
            normal, backward = sample(path, [coord, flipped])
            moving.append(normal)
            reverse.append(backward)
        reference_scores = []
        for ref in refs[name, day]:
            values = sample(ref, coords)
            if np.isfinite(values).sum() * 2 >= len(values):
                reference_scores.append(np.nanmean(values))
        count = len(reference_scores)
        median = np.median(reference_scores) if count else np.nan
        high = sum(s >= 3 for s in reference_scores)
        status = 'limited' if count < 3 else 'repeat' if median >= 2 or high >= 2 else 'clear'
        dx, dy = np.subtract(coords[-1], coords[0])
        distance = np.hypot(dx * np.cos(np.radians(coords[0][1])), dy) * 3600
        reverse_score = np.mean(reverse) if len(reverse) > 1 else np.nan
        table.writerow([name, day, len(images), fmt(np.mean(moving)), fmt(reverse_score),
                        fmt(distance), count, fmt(median), high, status])
    return out.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    (args.cache / 'refs').mkdir(exist_ok=True, parents=True)
    data = compare(args.cache, args.fetch)
    if args.check:
        if data != (HERE / 'comparisons.csv').read_text():
            raise SystemExit('Comparison results changed')
    else:
        print(data, end='')
