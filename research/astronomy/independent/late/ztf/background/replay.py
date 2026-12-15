"""Recompute nominal scores after dropping PS1 neighbors, without searching offsets."""

import argparse
import csv
import gzip
import io
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def key(row):
    return row['expid'], int(row['east']), int(row['north'])


def masked(rows, planned):
    included = [r for r in rows if r['center'] and math.isfinite(float(r['center'])) and not r['omit']]
    weight = sum(float(r['weight'])**2 for r in included)
    score = None
    if len(included) >= 32 and weight >= .5 * planned:
        score = sum(float(r['center']) * float(r['weight']) for r in included) / math.sqrt(weight)
    return len(included), weight / planned, score


def evaluate():
    with gzip.open(HERE / 'neighbors.csv.gz', 'rt') as stream:
        neighbors = {key(r): int(r['omit']) for r in csv.DictReader(stream)}
    if len(neighbors) != 192 * 121:
        raise ValueError('Missing reference distances')
    groups = defaultdict(lambda: defaultdict(list))
    with gzip.open(HERE.parent / 'contributions.csv.gz', 'rt') as stream:
        for r in csv.DictReader(stream):
            exp, east, north = key(r)
            r['omit'] = neighbors[exp, east, north]
            groups[r['year']][east, north].append(r)
    with (HERE.parent / 'summary.csv').open() as stream:
        summaries = list(csv.DictReader(stream))
    for summary in summaries:
        year = summary['year']
        if not summary['center']:
            yield [year, '', '', '', '', '', '']
            continue
        grid = groups[year]
        planned = sum(float(r['weight'])**2 for r in grid[0, 0])
        if any(len(rows) != 64 for rows in grid.values()):
            raise ValueError('Incomplete contributions')
        n, fraction, target = masked(grid.pop((0, 0)), planned)
        values = [masked(track, planned)[2] for track in grid.values()]
        controls = [v for v in values if v is not None]
        if len(controls) < 100 or target is None:
            yield [year, n, f'{fraction:.6f}', len(controls), summary['center'], '', '']
            continue
        center = median(controls)
        scale = 1.4826 * median(abs(value - center) for value in controls)
        score = (target - center) / scale
        yield [year, n, f'{fraction:.6f}', len(controls), summary['center'], f'{score:.6f}',
               sum(value >= target for value in controls)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    buf = io.StringIO()
    table = csv.writer(buf, lineterminator='\n')
    table.writerow('year kept weight_fraction controls original_center masked_center as_strong'.split())
    table.writerows(evaluate())
    path = HERE / 'masked.csv'
    if args.check:
        if path.read_text() != buf.getvalue():
            raise SystemExit('Masked score changed')
    else:
        path.write_text(buf.getvalue())
    print(buf.getvalue(), end='')
