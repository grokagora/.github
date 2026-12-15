"""Screen one position per successful night against unfiltered SkyBoT nominal positions."""

import csv
import subprocess
from pathlib import Path
from statistics import median

ROOT = Path(__file__).parent


def read(name):
    with (ROOT / name).open() as stream:
        return list(csv.DictReader(stream))


def positions():
    for field in ('2014-07-27', '2016-02-02'):
        rows = [r for r in read('deep/centroids.csv') if r['field'] == field]
        yield 'C024', 'T14', *(median(float(r[k]) for r in rows) for k in ('mjd_utc', 'ra_deg', 'dec_deg'))
    a, = [r for r in read('c024/trials.csv') if r['east'] == r['north'] == '0']
    for r, key in zip(read('c024/primary.csv'), 'ab', strict=True):
        yield 'C024', 'W84', float(r['mjd_mid']), float(a['ra_' + key]), float(a['dec_' + key])
    yield 'C023', 'W84', 60204.387751223, 49.56503051, 18.82414945
    yield "C023", "W84", 60948.340704031, 53.437116, 19.499584


if __name__ == '__main__':
    for name, site, day, ra, dec in positions():
        radius = 0.2 if int(day) == 59166 else 0.1
        url = ('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?'
               f'-ep={day + 2400000.5:.8f}&-ra={ra:.9f}&-dec={dec:.9f}'
               f'&-rd={radius}&-loc={site}&-mime=text&-output=basic&-filter=0')
        result = subprocess.check_output(['curl', '-fsSL', '--max-time', '60', '--retry', '2', url], text=True)
        if '# Flag: 1' not in result:
            raise ValueError(f'Check SkyBoT status at {day}')
        rows = [s.split('|') for s in result.splitlines() if not s.startswith('#') and '|' in s]
        nearest = min(rows, key=lambda row: float(row[7]))
        print(name, site, day, len(rows), nearest[1].strip(), nearest[7].strip(),
              'largest error', max(float(r[6]) for r in rows), url, flush=True)
