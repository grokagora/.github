"""Check the four-second lift studies against grouped simulation results."""

import csv
from itertools import product
from math import isfinite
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


def contact():
    # The centering control uses two offsets. Changed widths also include the center.
    sizes = {('nominal', 50): 48, ('offset', 50): 4, ('width', 48): 6, ('width', 52): 6}
    losses = {('nominal', 50): (96, 0), ('offset', 50): (8, 0),
              ('width', 48): (12, 12, 0), ('width', 52): (12, 12, 0)}
    slip = {48: (1.53, 0.48, 0.01), 52: (1.03, 5.06, 0.01)}
    peaks = {'full': [], 'fixed': [], 'known': []}
    groups = {}
    for row in rows('contact.csv'):
        key = row['test'], int(row['width_mm']), row['closure'], row['approximation']
        require(key not in groups, f'Duplicate Drake group {key}')
        reaction = float(row['max_pad_reaction_n'])
        slip_mm = float(row['max_crossing_slip_mm'])
        require(isfinite(reaction) and reaction > 0 and isfinite(slip_mm) and slip_mm >= 0,
                f'Invalid measurements for {key}')
        groups[key] = row
    for (test, width), n in sizes.items():
        modes = ('full', 'fixed', 'known') if test == 'width' else ('full', 'fixed')
        for index, mode in enumerate(modes):
            expected = losses[test, width][index]
            keys = [(test, width, mode, solver) for solver in ('Sap', 'Lagged', 'Similar')]
            require(all(key in groups for key in keys), f'Missing group for {test} {width} {mode}')
            batch = [groups.pop(key) for key in keys]
            require(all(int(r['transfers']) == n and int(r['divider_contacts']) == 0 for r in batch),
                    f'Check transfers for {test} {width} {mode}')
            counts = [int(r['both_pads_lost_contact']) for r in batch]
            require(counts == [0, expected // 2, expected // 2], f'Check contact for {width} {mode}')
            if test == 'width':
                peaks[mode].extend(float(r['max_pad_reaction_n']) for r in batch)
                worst = max(float(r['max_crossing_slip_mm']) for r in batch)
                require(round(worst, 2) == slip[width][index], f'Check slip for {width} {mode}')
            print(f'Drake {test}, {width} mm, {mode}: {sum(counts)}/{3 * n} interrupted')
    require(not groups, 'Unexpected Drake groups')
    require([round(max(v)) for v in peaks.values()] == [4060, 1388, 468], 'Check peak reactions')


if __name__ == '__main__':
    timing()
    recovery()
    contact()
