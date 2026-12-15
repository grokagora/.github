"""Look for a persistent counterpart to the exploratory September 2025 i-band peak."""

import argparse
import importlib.util
import io
import subprocess
from pathlib import Path

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('measure', HERE / 'measure.py')
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)

RA, DEC = 53.437116, 19.499584


def check(band):
    path = f'/rings.v3.skycell/1691/087/rings.v3.skycell.1691.087.stk.{band}.unconv.fits'
    url = f'https://ps1images.stsci.edu/cgi-bin/fitscut.cgi?red={path}&ra={RA}&dec={DEC}&size=320&format=fits'
    data = subprocess.check_output(['curl', '-fsSL', '--max-time', '60', '--retry', '2', url])
    image, header = fits.getdata(io.BytesIO(data), header=True)
    if 'BSOFTEN' in header or 'BOFFSET' in header:
        raise ValueError('Expected linear flux cutouts')
    x, y = WCS(header).world_to_pixel_values(RA, DEC)
    score = measure.filtered(image)
    yy, xx = np.indices(image.shape)
    distance = np.hypot(xx - x, yy - y) * 0.25
    local = score[distance <= 1]
    if not np.all(np.isfinite(local)):
        raise ValueError('Incomplete central coverage')
    j, i = np.unravel_index(np.nanargmax(np.where(distance <= 5, score, np.nan)), score.shape)
    return (f'{band},{local.max():.4f},{score[j, i]:.4f},{distance[j, i]:.3f},'
            f'{(x-i)*0.25:.3f},{(j-y)*0.25:.3f}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    data = 'band,max_within_1_arcsec,max_within_5_arcsec,peak_distance,peak_east,peak_north\n'
    for band in 'grizy':
        data += check(band) + '\n'
    if parser.parse_args().check:
        if data != (HERE / 'static.csv').read_text():
            raise SystemExit('Static reference changed')
    else:
        print(data, end='')
