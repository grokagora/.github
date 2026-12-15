"""Screen dark observing windows against older PS1 images of the same fields."""

import argparse
import csv
import io
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from astropy.io import fits

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / '.raw/windows'
sys.path.insert(0, str(HERE.parents[1] / 'nights'))
from measure import filtered, transform
from references import cutout, lookup


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def write(path, rows, check=False):
    stream = io.StringIO()
    table = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
    table.writeheader()
    table.writerows(rows)
    if check:
        if path.read_text() != stream.getvalue():
            raise ValueError(f'{path.name} changed')
    else:
        path.write_text(stream.getvalue())


def stacks(forecast, fetch, new):
    CACHE.mkdir(parents=True, exist_ok=True)
    file = HERE / 'references.csv'
    if new:
        centers = [dict(utc_mid=r['utc'], ra_deg=f"{float(r['ra_deg']):.9f}",
                        dec_deg=f"{float(r['dec_deg']):.9f}") for r in forecast[1::3]]
        write(CACHE / 'predictions.csv', centers)
        rows = lookup(CACHE)
    else:
        rows = read(file)
    with ThreadPoolExecutor(2) as pool:
        checked = list(pool.map(lambda row: cutout(row, fetch, CACHE, 512), rows))
    write(file, checked, not new)


def screen(rows, band):
    day = rows[0]['utc'][:10]
    data, header = fits.getdata(CACHE / f'{day}-{band}.fits', header=True)
    scores = filtered(data)
    if scores is None:
        return ''
    wcs = transform(header)
    # A 6″ radius encompasses the formal orbit ellipse with room for seeing.
    coords = np.array([[float(r['ra_deg']), float(r['dec_deg'])] for r in rows])
    centers = np.array(wcs.world_to_pixel_values(*coords.T)).T
    y, x = np.indices(scores.shape)
    pixels = np.stack([x, y], axis=-1)
    if (centers < 26).any() or (centers > 485).any():
        raise ValueError(f'Projection outside {day} cutout')
    mask = np.zeros_like(scores, dtype=bool)
    for start, stop in zip(centers[:-1], centers[1:]):
        direction = stop - start
        t = np.clip((pixels - start) @ direction / (direction @ direction), 0, 1)
        offset = pixels - start - t[..., None] * direction
        mask |= np.sum(offset**2, axis=-1) <= 24**2
    if not np.all(np.isfinite(scores[mask])):
        return ''
    return f'{np.max(scores[mask]):.3f}'


def evaluate(rows):
    for i in range(0, len(rows), 3):
        segment = rows[i:i + 3]
        first, mid, last = segment
        peaks = {b: screen(segment, b) for b in 'riz'}
        clear = all(value and float(value) < 5 for value in peaks.values())
        yield dict(site=mid['site'], start=first['utc'], stop=last['utc'], motion=mid['motion_2h'],
                   min_alt=mid['min_alt'], **peaks, clear=int(clear))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--lookup', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    rows = read(HERE / 'forecast.csv')
    stacks(rows, args.fetch, args.lookup)
    results = list(evaluate(rows))
    write(HERE / 'windows.csv', results, args.check)
    print(sum(r['clear'] for r in results), 'of', len(results), 'windows clear')
