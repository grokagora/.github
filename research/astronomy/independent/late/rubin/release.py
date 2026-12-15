"""Cross-check the small public list of DP2 detections associated with released bodies."""

import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np
from astropy.coordinates import angular_separation

from forecast import predict, solution

DIGEST = 'eac5aae28a14086acf96daae326c30377d93e2d7b691ece6cee1f10ba8c25c92'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    args = parser.parse_args()
    if hashlib.sha256(args.csv.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Unexpected public detection list')
    with args.csv.open() as stream:
        rows = list(csv.DictReader(stream))
    sky = predict(solution(), [float(r['mjd_utc']) for r in rows])
    observed = np.array([[float(r['ra_deg']), float(r['dec_deg'])] for r in rows])
    distances = np.degrees(angular_separation(*np.radians(sky).T, *np.radians(observed).T))
    closest = rows[np.argmin(distances)]
    print(len(rows), 'rows for', len({r['rubin_id'] for r in rows}), 'bodies')
    print(closest['rubin_id'], closest['utc'], f'{distances.min():.6f} degrees')
