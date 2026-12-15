"""Audit the archived annual decisions, simulations and follow-up opportunities offline."""

import csv
import gzip
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent


def read(name):
    with (HERE / name).open() as stream:
        return list(csv.DictReader(stream))


def require(condition, label):
    if not condition:
        raise ValueError(f'C024 follow-up mismatch at {label}')


def check_stacks():
    annual = read('ztf/summary.csv')
    require([r['year'] for r in annual] == ['2024', '2025', '2026'], 'calendar years')
    offsets = []
    passed = []
    for row in annual:
        year = row['year']
        forecast = [r for r in read('ztf/forecast.csv') if r['year'] == year]
        trials = [r for r in read('ztf/tracks.csv') if r['year'] == year]
        controls = [r for r in trials if (int(r['east']), int(r['north'])) != (0, 0) and r['peak']]
        require(len(forecast) == 64 and len(trials) == 121, year)
        if not row['peak']:
            require(not row['pass'] and row['outcome'].startswith('inconclusive'), year)
            require(not controls and not any(r['peak'] for r in trials), year)
            offsets.append(None)
            passed.append(None)
            continue
        require(len(controls) >= 100, year)
        require(len(controls) == int(row['controls']), year)
        peak = float(row['peak'])
        ties = sum(float(r['peak']) >= peak for r in controls)
        passed.append(peak >= 5 and not ties)
        require(ties == int(row['controls_at_least']) and int(row['pass']) == passed[-1], year)
        offsets.append(complex(float(row['peak_e']), float(row['peak_n'])))
        omitted = [r for r in read('ztf/jackknife.csv') if r['year'] == year]
        require({int(float(r['mjd_mid'])) for r in forecast} ==
                {int(r['omitted_mjd']) for r in omitted}, f'{year} omitted dates')
        require(min(float(r['peak_score']) for r in omitted) == float(row['jackknife_min']), year)
    first, second, third = offsets
    support = passed[0] and passed[1] and abs(first - second) <= 1
    repeat = None if passed[2] is None else support and passed[2] and abs(third - (first + second) / 2) <= 1
    print('Annual passes', passed, 'two-year support', support, 'replication', repeat)
    with gzip.open(HERE / 'ztf/background/neighbors.csv.gz', 'rt') as stream:
        objects = list(csv.DictReader(stream))
    require(len(objects) == 23232, 'neighbor table')
    for r in objects:
        require(int(r['omit']) == (float(r['distance_arcsec']) <= 3), r['expid'])


def check_simulations():
    counts = read('ztf/sensitivity/counts.csv')
    trials = read('ztf/sensitivity/trials.csv')
    require(len(counts) == 18 and len(trials) == 288, 'sensitivity sample')
    for row in counts:
        group = [r for r in trials if (r['year'], r['r_mag']) == (row['year'], row['r_mag'])]
        require(len({(r['east'], r['north']) for r in group}) == len(group) == 16, 'injection paths')
        passed = 0
        for r in group:
            if not r['peak']:
                continue
            above = float(r['peak']) >= 5 and float(r['peak']) > float(row['control_max'])
            require(above == (r['outcome'] == 'pass'), 'simulated-source outcome')
            passed += above
        require(int(row['passed']) == passed, 'simulated-source count')


def check_windows():
    windows = read('windows/windows.csv')
    positions = read('windows/forecast.csv')
    require(len(windows) == 26 and len(positions) == 78, 'opportunity counts')
    for i, row in enumerate(windows):
        first, mid, last = positions[i*3:i*3 + 3]
        require(row['start'] == first['utc'] and row['stop'] == last['utc'], 'times')
        require(float(mid['max_moon_alt']) <= -5 and float(mid['max_sun_alt']) <= -18, 'dark sky')
        require(float(row['min_alt']) >= 35 and float(row['motion']) >= 3, 'elevation and motion')
        require(int(row['clear']) == all(row[k] and float(row[k]) < 5 for k in 'riz'), 'foreground')
    require(sum(int(r['clear']) for r in windows) == 15, 'clear fields')


if __name__ == '__main__':
    for script in ('wide/check.py', 'ztf/audit.py', 'ztf/segments/check.py'):
        subprocess.run([sys.executable, '-IB', HERE / script], check=True)
    subprocess.run([sys.executable, '-IB', HERE / 'ztf/background/replay.py', '--check'], check=True)
    check_stacks()
    check_simulations()
    check_windows()
