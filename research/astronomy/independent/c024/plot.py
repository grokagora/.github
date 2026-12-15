"""Show the two sky positions on both nights on the same angular grid."""

import argparse
import csv
import importlib.util
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import map_coordinates

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('measure', HERE / 'measure.py')
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)

INK, TEAL, PAPER = '#103f3d', '#19685d', '#fffdf8'


def panel(fig, frame, ra, dec, i, j):
    ax = fig.add_axes([.164 + j * .408, .495 - i * .398, .38, .38])
    north, west = np.mgrid[-7:7:107j, -7:7:107j]
    x, y = frame.wcs.world_to_pixel_values(ra - west / (3600 * np.cos(np.radians(dec))), dec + north / 3600)
    scores = map_coordinates(frame.score, [y, x], order=1, mode='constant', cval=np.nan)
    ax.imshow(scores, cmap='magma', origin='lower', extent=(-7.066, 7.066, -7.066, 7.066),
              interpolation='nearest', vmin=-3, vmax=32)
    for sign in (-1, 1):
        segment = np.array([1.9, 2.7]) * sign
        ax.plot(segment, [0, 0], color='white', lw=1.1)
        ax.plot([0, 0], segment, color='white', lw=1.1)
    ax.plot([4, 6], [-5.95, -5.95], color='white', lw=2)
    ax.text(5, -5.55, '2″', size=12, ha='center', color='white')
    ax.set_axis_off()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    with (HERE / 'primary.csv').open() as f:
        rows = list(csv.DictReader(f))
    fig = plt.figure(figsize=(11, 11), facecolor=PAPER)
    fig.text(.04, .941, 'C024  /  One day of motion', color=INK, fontsize=26, weight='bold')
    for j in (0, 1):
        fig.text(.354 + .408 * j, .892, f'Position predicted for {13+j} Nov',
                 color=TEAL, fontsize=15, ha='center')
    for i, row in enumerate(rows):
        frame = measure.read(row, args.cache)
        fig.text(.025, .694 - i * .398, f'{13+i} Nov', size=17, weight='bold', color=INK)
        fig.text(.025, .666 - i * .398, '2020', size=15, color=INK)
        fig.text(.025, .626 - i * .398, f'#{row["expnum"]}', size=12, color=TEAL)
        for j, r in enumerate(rows):
            panel(fig, frame, float(r['ra_deg']), float(r['dec_deg']), i, j)
    fig.text(.04, .046, 'DECam  /  CTIO 4 m Blanco telescope  ·  Same scale in all four panels  ·  North up, east left',
             color=TEAL, size=12)
    fig.savefig(HERE / 'motion.png', dpi=140, metadata={'Software': 'Grokagora'})
