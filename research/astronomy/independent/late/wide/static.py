"""Apply the earlier PS1 stationary-source screen to the ESA trials."""

import argparse
import csv
import io
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CACHE = HERE / '.raw'
sys.path.insert(0, str(HERE.parents[1] / 'nights'))
from measure import number, reference, sky
from references import cutout, lookup


def read(name):
    with (HERE / name).open() as stream:
        return list(csv.DictReader(stream))


def save(name, rows, check):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    if check:
        if stream.getvalue() != (HERE / name).read_text():
            raise ValueError(f'{name} changed')
    else:
        (HERE / name).write_text(stream.getvalue())


def stacks(fetch, new):
    folder = CACHE / 'ps1'
    folder.mkdir(parents=True, exist_ok=True)
    records = lookup(HERE) if new else read('references.csv')
    with ThreadPoolExecutor(2) as pool:
        checked = list(pool.map(lambda row: cutout(row, fetch, folder, 1024), records))
    save('references.csv', checked, not new)
    print(f'{len(checked)} PS1 references verified')


def compare(date, frames, rows):
    valid = [r for r in rows if r['flag'] != 'missing']
    for row in rows:
        row.update(ref_bands='', r='', i='', z='', veto='', usable=0, passed=0)
    if valid:
        east = np.array([int(r['east']) + float(r['dx']) for r in valid])
        north = np.array([int(r['north']) + float(r['dy']) for r in valid])
        points = np.array([sky(r, east, north) for r in frames]).transpose(1, 0, 2)
        bands = [reference(date, b, points, CACHE) for b in 'riz']
        coverage = np.sum([covered for _, covered in bands], axis=0).min(axis=0)
        peaks = np.array([peak.max(axis=0) for peak, _ in bands])
        for k, row in enumerate(valid):
            usable = coverage[k] >= 2
            fixed = peaks[:, k].max() >= 5
            passed = usable and not fixed and row['flag'] == 'bright'
            row.update(ref_bands=coverage[k], veto=int(fixed), usable=int(usable), passed=int(passed))
            row.update({b: number(p[k]) for b, p in zip('riz', peaks)})
    center, = [r for r in rows if float(r['east']) == float(r['north']) == 0]
    controls = [r for r in rows if r is not center and r['usable']]
    qualified = [r for r in controls if r['passed']]
    strong = ''
    if center['score']:
        strong = sum(float(r['score']) >= float(center['score']) for r in qualified)
    if not center['usable'] or len(controls) < 60:
        result = 'inconclusive'
    elif center['flag'] == 'weak':
        result = 'weak'
    elif center['veto']:
        result = 'fixed'
    elif strong > 0.05 * len(controls):
        result = 'controls'
    else:
        result = 'supported'
    return dict(date=date, score=center['score'], ref_bands=center['ref_bands'], veto=center['veto'],
                usable=len(controls), passed=len(qualified), as_strong=strong, result=result)


def evaluate(check):
    forecasts = read('predictions.csv')
    trials = read('trials.csv')
    results = []
    for date in sorted({r['utc_mid'][:10] for r in forecasts}):
        rows = [r for r in trials if r['date'] == date]
        frames = [r for r in forecasts if r['utc_mid'][:10] == date]
        if len(frames) != 4 or len(rows) != 289:
            raise ValueError(f'Incomplete ESA trials for {date}')
        summary = compare(date, frames, rows)
        print(summary)
        results.append(summary)
    save('compared.csv', trials, check)
    save('decisions.csv', results, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--lookup', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    stacks(args.fetch, args.lookup)
    if not args.fetch:
        evaluate(args.check)
