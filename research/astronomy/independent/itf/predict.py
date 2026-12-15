"""Generate the frozen geocentric search tracks and a compact checkpoint table."""

import csv
import importlib.util
import io
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('trajectory', HERE.parent / 'trajectory.py')
trajectory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trajectory)


def tracks():
    dates = np.arange(51540., 61451., 2)
    for name in ('C023', 'C024'):
        solution = trajectory.solve(name)
        points = trajectory.predict(solution, ['500'] * len(dates), dates)
        yield name, solution, CubicSpline(dates, points)


def checkpoints():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['candidate', 'mjd_utc', 'ra_deg', 'dec_deg'])
    for name, _, path in tracks():
        for day in range(51544, 61450, 90):
            ra, dec = path(day)
            writer.writerow([name, day, f'{ra % 360:.8f}', f'{dec:.8f}'])
    return out.getvalue()


if __name__ == '__main__':
    print(checkpoints(), end='')
