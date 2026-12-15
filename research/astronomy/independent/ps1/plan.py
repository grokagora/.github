"""Fix single-epoch Pan-STARRS predictions using only file metadata."""

import csv
import importlib.util
import io
import sys
from pathlib import Path

import numpy as np
from astropy.time import Time

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('trajectory', HERE.parent / 'trajectory.py')
trajectory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trajectory)


def plan():
    out = io.StringIO()
    table = csv.writer(out, lineterminator='\n')
    table.writerow(['candidate', 'filename', 'mjd', 'ra', 'dec', 'minor', 'major', 'east', 'north'])
    for name in ('C023', 'C024'):
        with (HERE / 'warps.csv').open() as f:
            images = [r for r in csv.DictReader(f) if r['candidate'] == name]
        times = Time([float(r['mjd']) for r in images], format='mjd', scale='tai').utc.mjd
        solution = trajectory.solve(name)
        sky, cov = trajectory.predict(solution, ['F51'] * len(times), times, True)
        values, axes = np.linalg.eigh(cov)
        for row, coords, sizes, axis in zip(images, sky, np.sqrt(values), axes, strict=True):
            vector = axis[:, 1] * np.sign(axis[0, 1])
            table.writerow([name, row['filename'], row['mjd'], *(f'{x:.8f}' for x in coords),
                            *(f'{x:.4f}' for x in [*sizes, *vector])])
    return out.getvalue()


if __name__ == '__main__':
    data = plan()
    if '--check' in sys.argv:
        if data != (HERE / 'predictions.csv').read_text():
            raise SystemExit('Predictions changed')
    else:
        print(data, end='')
