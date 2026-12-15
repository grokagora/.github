"""Fix comparison fields along C024 using only the 16 earlier observations."""

import argparse
import csv
import importlib.util
import io
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('forecast16', HERE.parents[1] / 'nights/forecast.py')
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)
trajectory = source.load('trajectory.py')


def solution():
    orbit, rows, fit = source.solution()
    orbit.SITES['X05'] = (289.25058, 0.864981, -0.500958)
    return orbit, rows, fit


def predict(fit, times):
    return trajectory.predict(fit, ['X05'] * len(times), times)


def fields():
    dates = np.arange(60980, 61389.01, .25)
    path = predict(solution(), dates)
    stream = io.StringIO()
    table = csv.writer(stream, lineterminator='\n')
    table.writerow(['start_mjd', 'stop_mjd', 'ra', 'dec', 'radius_arcsec'])
    for start in range(60980, 61389, 10):
        stop = min(start + 10, 61389)
        arc = path[(dates >= start) & (dates <= stop)]
        ra, dec = arc[len(arc) // 2]
        offsets = (arc - [ra, dec]) * [np.cos(np.radians(dec)), 1]
        radius = int(np.ceil(3600 * np.linalg.norm(offsets, axis=1).max())) + 210
        table.writerow([start, stop, f'{ra:.9f}', f'{dec:.9f}', radius])
    return stream.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    if parser.parse_args().check:
        if fields() != (HERE / 'fields.csv').read_text():
            raise SystemExit('Forecast changed')
    else:
        print(fields(), end='')
