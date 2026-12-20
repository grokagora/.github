"""Recalculate the two four-second comparisons from grouped simulation counts."""

import csv
from itertools import product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
CONES = ('pyramidal', 'elliptic')


def rows(name):
    with (HERE / name).open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def require(test, message):
    if not test:
        raise ValueError(message)


def timing():
    cells = set(product(CONES, (1, 2), (0, 5), ('vertical', 'advance')))
    totals = [0] * 4
    paths = {}
    for row in rows('timing.csv'):
        key = row['cone'], int(row['step_ms']), int(row['under_mm']), row['motion']
        require(key in cells, f'Duplicate or unknown timing cell {key}')
        cells.remove(key)
        n = int(row['cases'])
        target, contact, base, early = map(int, (row['baseline_on_target'], row['baseline_contact'],
                                                row['baseline_clean'], row['early_clean']))
        require(n == early == 48 and 0 <= base <= target <= n, str(key))
        require(target - base <= contact <= n - base, str(key))
        totals = [x + y for x, y in zip(totals, (target, contact, base, early))]
        paths[key] = float(row['early_mean_path_cm'])
    require(not cells and totals == [365, 692, 76, 768], 'Check the clean placement counts')
    savings = [paths[k + ('vertical',)] - paths[k + ('advance',)]
               for k in product(CONES, (1, 2), (0, 5))]
    require((round(min(savings), 3), round(max(savings), 3)) == (7.824, 7.937), 'Check travel')
    print(f'1 kg: {totals[2]} to {totals[3]} clean, {totals[0] - totals[2]} baseline landings with contact')


def recovery():
    expected = {'earlier': (1116, 1104), 'route': (1536, 1529), 'two': (1536, 1536),
                'full': (1536, 1506), 'ease': (1536, 1536)}
    cells = set(product(CONES, (0.5, 1.0), (1, 2), expected))
    data = rows('recovery.csv')
    for row in data:
        key = row['cone'], float(row['mu']), int(row['step_ms']), row['method']
        require(key in cells, f'Duplicate or unknown recovery cell {key}')
        cells.remove(key)
        require(0 <= int(row['controlled']) <= int(row['clean']) <= int(row['cases']) == 192, str(key))
    require(not cells, 'Incomplete recovery grid')
    travel = {}
    for method, counts in expected.items():
        subset = [r for r in data if r['method'] == method]
        totals = tuple(sum(int(r[k]) for r in subset) for k in ('clean', 'controlled'))
        require(totals == counts, method)
        travel[method] = mean(float(r['mean_path_mm']) for r in subset)
        clearance = min(float(r['min_clearance_mm']) for r in subset)
        if method in ('two', 'ease'):
            require(round(clearance, 2) == {'two': 0.15, 'ease': 11.32}[method], method)
        print(f'2 kg, {method}: {totals[0]} clean, {totals[1]} controlled out of 1536')
    extra = travel['ease'] - travel['two']
    require(round(extra, 2) == 3.55, 'Check wrist travel')
    print(f'Longer correction: {extra:.2f} mm of extra mean travel')


if __name__ == '__main__':
    timing()
    recovery()
