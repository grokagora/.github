"""Get the three PS1 DR2 skycell stacks around each night's first forecast."""

import argparse
import csv
import hashlib
import io
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from astropy.io import fits
from astropy.wcs import WCS

HERE = Path(__file__).resolve().parent
CACHE = HERE / '.raw/ps1'
BASE = 'https://ps1images.stsci.edu/cgi-bin'
SIZE = 704


def request(endpoint, *args, data=None):
    return subprocess.check_output(['curl', '-fsSL', '--max-time', '90', '--retry', '2',
                                    *args, f'{BASE}/{endpoint}'], input=data)


def lookup(folder=HERE):
    first = {}
    with (folder / 'predictions.csv').open() as stream:
        for row in csv.DictReader(stream):
            first.setdefault(row['utc_mid'][:10], (row['ra_deg'], row['dec_deg']))
    centers = {point: date for date, point in first.items()}
    coords = ''.join(f'{ra} {dec}\n' for ra, dec in centers).encode()
    reply = request('ps1filenames.py', '-F', 'type=stack', '-F', 'filters=riz',
                    '-F', 'file=@-;filename=sky.txt', data=coords)
    rows = []
    for row in csv.DictReader(reply.decode().splitlines(), delimiter=' ', skipinitialspace=True):
        ra, dec = (format(float(row[k]), '.9f') for k in ('ra', 'dec'))
        rows.append(dict(date=centers[ra, dec], ra=ra, dec=dec, band=row['filter'],
                         filename=row['filename']))
    if sorted((r['date'], r['band']) for r in rows) != sorted(
            (date, band) for date in centers.values() for band in 'riz'):
        raise ValueError('Missing or ambiguous skycell')
    return sorted(rows, key=lambda r: (r['date'], r['band']))


def cutout(row, fetch, cache=CACHE, size=SIZE):
    path = cache / f"{row['date']}-{row['band']}.fits"
    if not path.exists() and fetch:
        data = request(f"fitscut.cgi?red={row['filename']}&ra={row['ra']}&dec={row['dec']}"
                       f"&size={size}&format=fits")
        with fits.open(io.BytesIO(data)) as hdus:
            if hdus[0].data.shape != (size, size):
                raise ValueError(f'Bad reference {path.name}')
        path.with_suffix('.part').write_bytes(data)
        path.with_suffix('.part').replace(path)
    # Hash science pixels. The server may regenerate the FITS header.
    pixels, header = fits.getdata(path, header=True)
    center = WCS(header).world_to_pixel_values(float(row['ra']), float(row['dec']))
    if (pixels.shape != (size, size) or header['FPA.FILTER'].split('.')[0] != row['band']
            or not all(abs(v - size / 2) < 1.5 for v in center)):
        raise ValueError(f'Wrong sky patch for {path.name}')
    digest = hashlib.sha256(pixels.astype('>f4').tobytes()).hexdigest()
    if row.get('pixels_sha256', digest) != digest:
        raise ValueError(f'Changed data for {path.name}')
    return dict(row, pixels_sha256=digest)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true')
    parser.add_argument('--lookup', action='store_true')
    args = parser.parse_args()
    manifest = HERE / 'references.csv'
    CACHE.mkdir(parents=True, exist_ok=True)
    if args.lookup:
        rows = lookup()
    else:
        with manifest.open() as stream:
            rows = list(csv.DictReader(stream))
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(lambda row: cutout(row, args.fetch), rows))
    if args.lookup:
        with manifest.open('w') as stream:
            writer = csv.DictWriter(stream, fieldnames=results[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(results)
    print(f'{len(results)} reference images verified')
