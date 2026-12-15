"""Measure nearest stack-catalog distances for the ZTF track centers."""

import argparse
import csv
import gzip
import io
import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
from astropy.coordinates import SkyCoord

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / '.raw/ps1catalog'
URL = 'https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv'
GRID = np.mgrid[-5:6, -5:6].reshape(2, -1).T * 10


def regions():
    groups = defaultdict(list)
    with (HERE.parent / 'forecast.csv').open() as stream:
        for row in csv.DictReader(stream):
            ra, dec = float(row['ra']), float(row['dec'])
            center = tuple(round(round(x / .15) * .15, 3) for x in (ra, dec))
            groups[center].append(row)
    return groups.items()


def field(item):
    (ra, dec), rows = item
    radius = .14
    path = CACHE / f'{ra}_{dec}.csv'
    if not path.exists():
        query = urlencode(dict(ra=ra, dec=dec, radius=radius,
                               columns='[objID,raStack,decStack]', pagesize=25000))
        data = subprocess.check_output(['curl', '-fsSL', '--max-time', '90', '--retry', '2',
                                        f'{URL}?{query}'])
        if not data.startswith(b'objID,raStack,decStack'):
            raise ValueError(f'Unexpected Pan-STARRS result for {ra}, {dec}')
        path.write_bytes(data)
    with path.open() as stream:
        objects = list(csv.DictReader(stream))
    if not 0 < len(objects) < 25000:
        raise ValueError(f'Empty or truncated sky field at {ra}, {dec}')
    objects = [r for r in objects if 0 <= float(r["raStack"]) < 360 and abs(float(r["decStack"])) <= 90]
    center = SkyCoord(ra, dec, unit='deg')
    stars = SkyCoord([(float(r['raStack']), float(r['decStack'])) for r in objects], unit='deg')
    start = np.array([(float(r['ra']), float(r['dec'])) for r in rows])
    scale = np.column_stack((np.cos(np.radians(start[:, 1])), np.ones(len(start)))) * 3600
    positions = start[:, None, :] + GRID / scale[:, None, :]
    tracks = SkyCoord(*positions.reshape(-1, 2).T, unit='deg')
    if center.separation(tracks).deg.max() + 3 / 3600 >= radius:
        raise ValueError('Insufficient padding for a catalog search')
    match, distance, _ = tracks.match_to_catalog_sky(stars)
    print(path.stem, len(objects), len(rows), flush=True)
    records = []
    for i, sep in enumerate(distance.arcsec):
        frame, index = divmod(i, len(GRID))
        row = rows[frame]
        records.append([row['year'], row['expid'], *GRID[index], objects[match[i]]['objID'],
                        f'{sep:.6f}', int(sep <= 3)])
    return records


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(2) as pool:
        rows = [r for result in pool.map(field, regions()) for r in result]
    if len(rows) != 192 * 121:
        raise ValueError('Incomplete control grid')
    buf = io.StringIO()
    table = csv.writer(buf, lineterminator='\n')
    table.writerow('year expid east north object_id distance_arcsec omit'.split())
    table.writerows(sorted(rows))
    file = HERE / 'neighbors.csv.gz'
    if args.check:
        if gzip.decompress(file.read_bytes()) != buf.getvalue().encode():
            raise SystemExit('PS1 distances changed')
    else:
        file.write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))
