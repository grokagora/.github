"""Estimate the later DECam displacement implied by the earlier Pan-STARRS shift."""

import csv
import importlib.util
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('trajectory', HERE / 'trajectory.py')
trajectory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trajectory)


def read(path):
    with (HERE / path).open() as f:
        return list(csv.DictReader(f))


def forecast(name, targets):
    orbit, rows, fit = trajectory.solve(name)
    days = {int(r['mjd_day']) for r in read('ps1/nights.csv') if r['candidate'] == name and int(r['used'])}
    shift, = [float(r['along_sigma']) for r in read('ps1/tracks.csv')
              if r['candidate'] == name and r['cross_arcsec'] == '0']
    early = []
    for r in read('ps1/predictions.csv'):
        if r['candidate'] == name and int(float(r['mjd'])) in days:
            early.append(('F51', float(r['mjd']), float(r['ra']), float(r['dec']), np.nan))
            days.remove(int(float(r['mjd'])))
    late = [('W84', mjd, 0, 0, np.nan) for mjd in targets]
    residual, _ = orbit.model(rows + early + late, planets=True)
    sky = residual(fit.x)[-len(late):] / 3600
    scale = np.column_stack((np.cos(np.radians(sky[:, 1])), np.ones(len(late))))
    jac = []
    for step in np.diag(fit.x * 1e-5):
        d = residual(fit.x + step) - residual(fit.x - step)
        d[-len(late):] *= scale
        jac.append(d[len(rows):] / (2 * step.sum()))
    cov = np.linalg.inv(fit.jac.T @ fit.jac)
    directions = np.stack(jac, axis=-1) @ np.linalg.cholesky(cov)
    lines = directions[:len(early)]
    _, _, axes = np.linalg.svd(lines, full_matrices=False)
    sign = np.sign(np.sum(lines[:, 0] * axes[:, 0], axis=1))
    mean = np.mean(axes[:, 0] * sign[:, None], axis=0)
    offset = directions[len(early):] @ mean * shift / (mean @ mean)
    for mjd, (x, y) in zip(targets, offset, strict=True):
        print(f'{name},{mjd:.8f},{x:.4f},{y:.4f}')


if __name__ == '__main__':
    print('candidate,mjd_utc,east_arcsec,north_arcsec')
    later = [float(r['mjd_mid']) for r in read('c023/predictions.csv')
             if r['frame'].startswith(('c4d_230917', 'c4d_251027', 'c4d_250930', 'c4d_230830'))]
    forecast('C023', later)
    forecast('C024', [float(r['mjd_mid']) for r in read('c024/primary.csv')])
