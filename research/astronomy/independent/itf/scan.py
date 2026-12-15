"""Cross-match a compressed MPC isolated-tracklet snapshot against two frozen paths."""

import argparse
import gzip
import hashlib
import importlib.util
from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("predict", Path(__file__).with_name("predict.py"))
forecast = importlib.util.module_from_spec(spec)
spec.loader.exec_module(forecast)

DIGEST = 'f50a7d7016dfa8d6a6f5d7e049d0425bbe579fc1acbc394d6b366dbc889e9a8c'
GRID = list(product(range(-60, 61, 30), repeat=2))


@lru_cache(maxsize=1024)
def month_start(ym):
    year, month = map(int, ym.split())
    return (date(year, month, 1) - date(1858, 11, 17)).days - 1


def angle(field):
    parts = field.split()
    if len(parts) != 3:
        raise ValueError('Unexpected coordinate precision')
    return int(parts[0]) + int(parts[1]) / 60 + float(parts[2]) / 3600


def nearby(batch, curves):
    time, ra, dec = np.array([row[2:] for row in batch]).T
    for name, _, curve in curves:
        a, b = curve(time).T
        x = ((ra - a + 180) % 360 - 180) * np.cos(np.radians(b))
        for i in np.flatnonzero(np.hypot(x, dec - b) <= 120 / 3600):
            yield name, batch[i]


def screen(source, curves):
    counts = Counter()
    found = defaultdict(list)
    batch = []
    with gzip.open(source, 'rb') as lines:
        for line in lines:
            counts['lines'] += 1
            if len(line.rstrip(b'\r\n')) != 80 or line[14:15] in (b's', b'r', b'v'):
                counts['other'] += 1
                continue
            if not b'2000' <= line[15:19] <= b'2026':
                continue
            # The full two-day tracks stay within RA 357–360 or 0–59 and Dec 1–20.
            if line[32:34] not in {b'23', b'00', b'01', b'02', b'03', b'04'}:
                continue
            if line[44:45] != b'+' or line[45:47] > b'22':
                continue
            try:
                mjd = month_start(line[15:22]) + float(line[23:32])
                ra = 15 * angle(line[32:44])
                dec = angle(line[45:56])
            except ValueError:
                counts['unparsed'] += 1
                continue
            if not 51544 <= mjd < 61390:
                continue
            counts['region'] += 1
            batch.append((line[:12].strip().decode(), line[77:80].decode(), mjd, ra, dec))
            if len(batch) == 50000:
                for name, row in nearby(batch, curves):
                    found[name].append(row)
                batch.clear()
    if batch:
        for name, row in nearby(batch, curves):
            found[name].append(row)
    print(dict(counts))
    return found


def sites(path):
    stations = {}
    for line in path.read_text().splitlines():
        fields = line.split()
        if len(fields) >= 4 and len(fields[0]) == 3:
            try:
                stations[fields[0]] = tuple(map(float, fields[1:4]))
            except ValueError:
                continue
    return stations


def pairs(rows):
    groups = defaultdict(list)
    for identifier, station, time, east, north in rows:
        groups[identifier, station, int(time)].append((time, east, north))
    for key, group in groups.items():
        for (t1, x1, y1), (t2, x2, y2) in combinations(sorted(group), 2):
            if (t2 - t1) * 1440 >= 10 and np.hypot(x2 - x1, y2 - y1) <= 1:
                yield key
                break


def compare(solution, rows):
    stations = [r[1] for r in rows]
    dates = [r[2] for r in rows]
    positions, cov = forecast.trajectory.predict(solution, stations, dates, True)
    offsets = (np.array([r[3:] for r in rows]) - positions) * 3600
    offsets[:, 0] = ((offsets[:, 0] + 648000) % 1296000 - 648000) * np.cos(np.radians(positions[:, 1]))
    radius = np.linalg.norm(offsets, axis=1)
    print('Nearest nominal positions (arcsec)', np.round(np.sort(radius), 3))
    print('Smallest distance in major-axis units', np.min(radius / np.sqrt(np.linalg.eigvalsh(cov)[:, 1])))
    for shift in GRID:
        ix = np.flatnonzero(np.linalg.norm(offsets - shift, axis=1) <= 3)
        matches = [(*rows[i][:3], *offsets[i]) for i in ix]
        if shift == (0, 0):
            for i, match in zip(ix, matches, strict=True):
                print(match, np.sqrt(np.linalg.eigvalsh(cov[i])))
        if matches:
            print(shift, len(matches), list(pairs(matches)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('codes', type=Path)
    parser.add_argument('--updated', action='store_true', help='allow a later edition of the same archive')
    args = parser.parse_args()
    with args.snapshot.open('rb') as raw:
        digest = hashlib.file_digest(raw, 'sha256').hexdigest()
        print('Archive SHA-256', digest)
        if digest != DIGEST and not args.updated:
            raise SystemExit('This is not the frozen archive')
    curves = list(forecast.tracks())
    found = screen(args.snapshot, curves)
    for name, solution, _ in curves:
        rows = found[name]
        solution[0].SITES.update(sites(args.codes))
        print(name, len(rows), 'missing observatory codes', set(r[1] for r in rows) - solution[0].SITES.keys())
        if rows:
            compare(solution, rows)
