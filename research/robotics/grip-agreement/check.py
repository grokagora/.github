"""Recount matching grip settings from grouped pairs, using only the standard library."""
import csv
from collections import Counter
from decimal import Decimal
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
SETTINGS = set(product((1, 2, 4), (0.25, 0.5, 1), (0, 150, 300), (0.4, 0.85)))
MODELS = ('pyramidal', 'elliptic')
WAITS = (240, 400)
READINGS = (0, 5)
COLUMNS = ('both_clean', 'forward_only', 'vertical_only', 'both_failed', 'forward_shorter',
           'vertical_contacts', 'forward_contacts')


def setting(row):
    return int(row['mass_kg']), float(row['grip_mu']), int(row['force_n']), float(row['command_limit'])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def recount():
    remaining = set(product(SETTINGS, MODELS, WAITS, READINGS))
    passes = {}
    totals = Counter()
    with (HERE / 'counts.csv').open(newline='', encoding='utf-8') as stream:
        for row in csv.DictReader(stream):
            key = setting(row), row['model'], int(row['grasp_ms']), int(row['under_mm'])
            require(key in remaining, f'Duplicate or unexpected condition {key}')
            remaining.remove(key)
            counts = {name: int(row[name]) for name in COLUMNS}
            require(min(counts.values()) >= 0, f'Negative count at {key}')
            both, forward, vertical, failed, shorter, v_hits, f_hits = counts.values()
            require(both + forward + vertical + failed == 48, f'Incorrect pair count at {key}')
            require(v_hits <= forward + failed and f_hits <= vertical + failed, f'Contact count at {key}')
            saving = Decimal(row['saved_total_cm'])
            require(saving.is_finite() and shorter == both and (saving > 0 if both else saving == 0),
                    f'Check paired travel at {key}')
            passes[key] = both == 48 and saving >= 48 * Decimal('0.5')
            totals.update(counts)
    require(not remaining, 'Incomplete grid')
    require(tuple(totals[c] for c in COLUMNS) == (12041, 784, 114, 7797, 12041, 6612, 6871),
            'Check paired outcomes and divider contacts')
    return {(model, wait): {s for s in SETTINGS if all(passes[s, model, wait, r] for r in READINGS)}
            for model, wait in product(MODELS, WAITS)}


def check():
    grid = recount()
    with (HERE.parent / 'grip.csv').open(newline='', encoding='utf-8') as stream:
        prior = {setting(r) for r in csv.DictReader(stream) if int(r['both_clean']) == 96
                 and min(Decimal(r[k]) for k in ('exact_saved_total_cm', 'low_saved_total_cm')) >= 24}
    extra = {(1, 1, 150, limit) for limit in (0.4, 0.85)}
    for wait, expected in ((240, (12, 0, 22, 20)), (400, (14, 0, 30, 10))):
        p, e = (grid[model, wait] for model in MODELS)
        counts = len(p & e), len(p - e), len(e - p), len(SETTINGS - p - e)
        require(counts == expected, f'Check friction agreement at {wait} ms')
        require(p & e == (prior if wait == 240 else prior | extra), f'Check passing settings at {wait} ms')
        print(f'{wait} ms: both {counts[0]}, pyramidal only {counts[1]}, elliptic only {counts[2]}, '
              f'neither {counts[3]}')


if __name__ == '__main__':
    check()
