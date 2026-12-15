"""Retrieve the public Fink cone summaries for the frozen Rubin fields."""

import csv
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / '.raw/rubin'
URL = 'https://api.lsst.fink-portal.org/api/v1/conesearch'
COLUMNS = 'r:diaSourceId,r:diaObjectId,r:midpointMjdTai,r:ra,r:dec,r:band,r:psfFlux,r:psfFluxErr'


def fetch(row):
    filename = CACHE / (row['start_mjd'] + '.json')
    query = urlencode(dict(ra=row['ra'], dec=row['dec'], radius=row['radius_arcsec'],
                           columns=COLUMNS, **{'output-format': 'json'}))
    if not filename.exists():
        data = subprocess.check_output(['curl', '-fsSL', '--max-time', '90', '--retry', '2',
                                        f'{URL}?{query}'])
        records = json.loads(data)
        if not isinstance(records, list) or any(set(COLUMNS.split(',')) - r.keys() for r in records):
            raise ValueError(f'Unexpected broker result for {filename.name}')
        filename.write_bytes(data)
    print(filename.stem, len(json.loads(filename.read_bytes())), flush=True)


if __name__ == '__main__':
    CACHE.mkdir(parents=True, exist_ok=True)
    with (HERE / 'fields.csv').open() as stream, ThreadPoolExecutor(2) as pool:
        list(pool.map(fetch, csv.DictReader(stream)))
