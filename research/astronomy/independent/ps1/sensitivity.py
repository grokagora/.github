"""Recompute the Pan-STARRS rankings at FITS midpoints and with split-night selection."""

import argparse
import csv
import importlib.util
import io
from collections import defaultdict
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.time import Time

HERE = Path(__file__).parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


measure = load('measure')
plan = load('plan')


def midpoint(rows, cache):
    headers = [fits.getheader(cache / r['filename']) for r in rows]
    if any(h['TIMESYS'] != 'TAI' for h in headers):
        raise ValueError('Check warp time system')
    seconds = np.array([h['EXPTIME'] for h in headers])
    dates = Time([h['MJD-OBS'] for h in headers], format='mjd', scale='tai').utc.mjd + seconds / 172800
    solution = plan.trajectory.solve(rows[0]['candidate'])
    coords = plan.trajectory.predict(solution, ['F51'] * len(dates), dates)
    old = np.array([[float(r['ra']), float(r['dec'])] for r in rows])
    distances = 3600 * (coords - old) * np.column_stack((np.cos(np.radians(old[:, 1])), np.ones(len(dates))))
    print(rows[0]['candidate'], 'maximum time correction in arcseconds', np.linalg.norm(distances, axis=1).max())
    return [{**r, 'ra': ra, 'dec': dec} for r, (ra, dec) in zip(rows, coords, strict=True)]


def score(nights, minimum):
    means = measure.average(nights)
    counts = np.isfinite(nights).sum(axis=0)
    means[(counts < minimum) | (2 * counts < counts.max(axis=1, keepdims=True))] = np.nan
    return np.nanargmax(means, axis=1)


def inspect(name, rows, cache, out):
    groups = defaultdict(list)
    for row in midpoint(rows, cache):
        groups[int(float(row['mjd']))].append(measure.measure(row, cache, False))
    nights = np.array([measure.average(samples) for _, samples in sorted(groups.items())])
    nights = nights[np.isfinite(nights[:, 0]).any(axis=1)]
    tracks = np.arange(len(measure.ACROSS))
    best = score(nights, 8)
    halves = [nights[i::2] for i in (0, 1)]
    alternate = [score(subset, 4) for subset in halves]
    selected = np.concatenate([h[:, tracks, other] for h, other in zip(halves, alternate[::-1], strict=True)])
    for test, values in [('midpoint', nights[:, tracks, best]), ('split', selected)]:
        means = measure.average(values)
        if not np.all(np.isfinite(means)):
            raise ValueError('Empty comparison track')
        out.writerow([name, test, np.isfinite(values[:, 0]).sum(), f'{means[0]:.5f}',
                      f'{max(means[1:]):.5f}', sum(means[1:] >= means[0])])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    with (HERE / 'predictions.csv').open() as stream:
        images = list(csv.DictReader(stream))
    data = io.StringIO()
    table = csv.writer(data, lineterminator='\n')
    table.writerow(['candidate', 'test', 'nights', 'score', 'strongest_control', 'controls_at_least_as_high'])
    for target in ('C023', 'C024'):
        inspect(target, [r for r in images if r['candidate'] == target], args.cache, table)
    path = HERE / 'sensitivity.csv'
    if args.check:
        if data.getvalue() != path.read_text():
            raise SystemExit('Sensitivity results changed')
    else:
        path.write_text(data.getvalue())
    print(data.getvalue())
