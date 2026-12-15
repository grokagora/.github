"""Recheck the public DECam exposure selection and space telescope image centers."""

import argparse
import csv
import io
import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
from astropy.coordinates import angular_separation

from wide.ephem import forecast, geocentric, model

HERE = Path(__file__).resolve().parent
CACHE = HERE / '.raw'
sys.path.insert(0, str(HERE.parent / 'c024'))
from inventory import query


def mast(refresh):
    path = CACHE / 'mast.json'
    if refresh:
        limits = {'obs_collection': ['HST', 'JWST'], 's_ra': [dict(min=42, max=63)],
                  's_dec': [dict(min=10, max=19)], 't_min': [dict(min=59184, max=61390)]}
        filters = [dict(paramName=k, values=v) for k, v in limits.items()]
        columns = 'obs_collection,obs_id,t_min,t_max,s_ra,s_dec,t_exptime,instrument_name,dataproduct_type'
        request = dict(service='Mast.Caom.Filtered', params=dict(columns=columns, filters=filters),
                       format='json', pagesize=50000, page=1)
        raw = subprocess.check_output(['curl', '-fsSL', '--max-time', '90', '--retry', '2',
                                       '--data', urlencode({'request': json.dumps(request)}),
                                       'https://mast.stsci.edu/api/v0/invoke'])
        path.write_bytes(raw)
    result = json.loads(path.read_bytes())
    if result['status'] != 'COMPLETE' or result['paging']['pagesFiltered'] != 1:
        raise ValueError('Incomplete MAST results')
    return [r for r in result['data'] if r['dataproduct_type'] == 'image' and r['t_min'] < 61389]


def decam(refresh):
    fields = ['archive_filename', 'EXPNUM', 'ra_center', 'dec_center', 'MJD-OBS',
              'exposure', 'ifilter', 'release_date', 'proposal', 'md5sum']
    rows = []
    for lo, hi in [(42, 50), (50, 58), (58, 63)]:
        path = CACHE / f'{lo}.json'
        if refresh:
            limits = [['ra_center', lo, hi], ['dec_center', 10, 19], ['caldat', '2020-11-29', '2026-12-15']]
            path.write_text(json.dumps(query(fields, limits)))
        rows.extend(json.loads(path.read_text()))
    return [r for r in rows if r['MJD-OBS'] and 59184 <= r['MJD-OBS'] < 61389
            and r['release_date'] <= '2026-12-15']


def separation(predicted, centers):
    return np.degrees(angular_separation(*np.radians(predicted).T, *np.radians(centers).T))


def screen(refresh):
    fit = forecast.solution()
    images = mast(refresh)
    for telescope in ['HST', 'JWST']:
        rows = [r for r in images if r['obs_collection'] == telescope]
        mid = [(r['t_min'] + r['t_max']) / 2 for r in rows]
        distances = separation(geocentric(fit, mid), [(r['s_ra'], r['s_dec']) for r in rows])
        near = int((distances < .20).sum())
        yield [telescope, len(rows), rows[np.argmin(distances)]['obs_id'],
               f'{distances.min():.6f}', 0.20, near, '']
    rows = decam(refresh)
    mid = [r['MJD-OBS'] + r['exposure'] / 172800 for r in rows]
    sky = model.predict(fit, ['W84'] * len(rows), mid)
    distances = separation(sky, [(r['ra_center'], r['dec_center']) for r in rows])
    with (HERE.parent / 'c024/coverage.csv').open() as stream:
        seen = {int(r['expnum']) for r in csv.DictReader(stream)}
    near = {r['EXPNUM'] for r, d in zip(rows, distances) if d < 1.30}
    yield ['DECam', len(rows), rows[np.argmin(distances)]['EXPNUM'], f'{distances.min():.6f}',
           1.30, len(near), len(near - seen)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    CACHE.mkdir(exist_ok=True)
    buf = io.StringIO()
    table = csv.writer(buf, lineterminator='\n')
    table.writerow('archive products nearest_id separation_deg radius_deg nearby new_exposures'.split())
    table.writerows(screen(args.fetch))
    if args.check and buf.getvalue() != (HERE / 'coverage.csv').read_text():
        raise SystemExit('Archive snapshot changed')
    print(buf.getvalue(), end='')
