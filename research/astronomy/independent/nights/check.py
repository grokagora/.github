"""Recompute the C024 decisions using only the archived trial tables."""

import csv
import math
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent


def read(name):
    with (HERE / name).open() as stream:
        return list(csv.DictReader(stream))


def require(ok, label):
    if not ok:
        raise ValueError(f'C024 nightly test changed at {label}')


def check():
    positions = read('predictions.csv')
    frames = read('frames.csv')
    images = read('archive.csv')
    references = read('references.csv')
    nights = read('nights.csv')
    paths = read('trials.csv')
    dates = [r['date'] for r in nights]
    require(len(positions) == 27 and len(set(dates)) == len(dates) == 17, 'sample')
    require([p['utc_mid'][:10] for p in positions] == [r['date'] for r in frames], 'dates')
    for p, r, h in zip(positions, frames, images, strict=True):
        require(p['expnum'] == r['expnum'] == h['expnum'] and p['band'] == r['band'] == h['band'],
                p['expnum'])
    first = {p['utc_mid'][:10]: p for p in reversed(positions)}
    require([(r['date'], r['band']) for r in references] == list(product(dates, 'irz')), 'references')
    for r in references:
        p = first[r['date']]
        require((r['ra'], r['dec']) == (p['ra_deg'], p['dec_deg']), r['filename'])

    shifts = set(product(range(-56, 57, 8), repeat=2))
    require(len(paths) == len(dates) * len(shifts), 'trial count')
    supported = []
    controls = Counter()
    usable = 0
    for night in nights:
        date = night['date']
        sample = [r for r in frames if r['date'] == date]
        n = len(sample)
        require(n == int(night['frames']), date)
        grid = {(int(r['shift_e']), int(r['shift_n'])): r for r in paths if r['date'] == date}
        require(grid.keys() == shifts, date)
        center = grid[0, 0]
        scores = [float(r['score']) for r in sample]
        require(abs(sum(scores) / math.sqrt(n) - float(center['score'])) < 2e-6, date)
        require(sum(value >= 3 for value in scores) == int(center['hits']), date)
        for key in ('score', 'hits', 'offset_e', 'offset_n'):
            require(center[key] == night[key], date)
        for b in 'riz':
            require(max(float(r[b]) for r in sample) == float(center[b]), date)
        require(max(float(center[b]) for b in 'riz') == float(night['ps1_max']), date)

        reasons = []
        used = passed = strong = 0
        for offset, r in grid.items():
            covered = int(r['valid']) >= 0.9 * int(r['grid']) and int(r['ref_bands']) >= 2
            bright = bool(r['score']) and float(r['score']) >= 6
            enough = n == 1 or int(r['hits']) >= max(2, (n + 1) // 2)
            fixed = any(r[b] and float(r[b]) >= 5 for b in 'riz')
            qualifies = covered and bright and enough and not fixed
            require((covered, fixed, qualifies) == tuple(int(r[k]) for k in ('usable', 'veto', 'passed')),
                    (date, offset))
            if offset == (0, 0):
                if not covered:
                    reasons.append('coverage')
                if not bright:
                    reasons.append('weak')
                if not enough:
                    reasons.append('frames')
                if fixed:
                    reasons.append('fixed')
                continue
            used += covered
            if qualifies:
                passed += 1
                strong += float(r['score']) >= float(center['score'])
                controls[offset] += 1
        require((used, passed, strong) == tuple(int(night[k]) for k in ('usable', 'passed', 'as_strong')), date)
        usable += used
        if used < 60 and 'coverage' not in reasons:
            reasons.insert(0, 'coverage')
        if strong > 0.05 * used:
            reasons.append('controls')
        require(('+'.join(reasons) or 'supported') == night['result'], date)
        if not reasons:
            supported.append(date)
    later = [d for d in supported if d >= '2020-12-01']
    repeated = len(supported) >= 4 and len({d[:4] for d in supported}) >= 2 and len(later) >= 2
    require(len(supported) == 7 and later == ['2025-09-30'] and not repeated, 'recovery criterion')
    require((usable, sum(controls.values()), max(controls.values())) == (3321, 22, 1), 'controls')
    print(f'C024 passed on {len(supported)}/17 nights, {len(later)}/10 after November 2020')
    print(f'{sum(controls.values())}/{usable} valid control trials passed, none twice at the same shift')


if __name__ == '__main__':
    check()
