"""Render the mean spatial score and the 40 comparison maxima for each PS1 path."""

import argparse
import importlib.util
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('compare', HERE / 'compare.py')
compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare)
measure = compare.measure
INK, TEAL, PAPER = '#103f3d', '#19685d', '#fffdf8'


def stack(name, shift, cache):
    samples = defaultdict(list)
    j = np.argmin(abs(measure.ALONG - shift))
    north, west = np.mgrid[-5:5:81j, -5:5:81j]
    for row in compare.read('predictions.csv'):
        if row['candidate'] != name or not np.isfinite(measure.measure(row, cache, False)[0, j]):
            continue
        image, header = fits.getdata(cache / row['filename'], header=True)
        ra, dec = compare.location(row, shift)
        sky_ra = ra - west / (3600 * np.cos(np.radians(dec)))
        i, k = WCS(header).world_to_pixel_values(sky_ra, dec + north / 3600)
        data = map_coordinates(measure.filtered(image), [k, i], order=1, mode='constant', cval=np.nan)
        samples[int(float(row['mjd']))].append(data.clip(-4, 4))
    daily = np.stack([measure.average(frames) for frames in samples.values()])
    mean = measure.average(daily)
    mean[np.isfinite(daily).sum(axis=0) < len(samples) * 0.75] = np.nan
    return mean, len(samples)


def panel(fig, left, name, cache):
    scores = [r for r in compare.read('tracks.csv') if r['candidate'] == name]
    chosen = scores[0]
    value = float(chosen['score'])
    image, count = stack(name, float(chosen['along_sigma']), cache)
    if abs(image[40, 40] - value) > 1e-4 or count != int(chosen['nights']):
        raise ValueError(f'Central pixel does not reproduce the score for {name}')
    fig.text(left, .833, name, size=21, color=INK, weight='bold')
    fig.text(left + .43, .835, f'{count} nights', size=15, color=TEAL, ha='right')
    ax = fig.add_axes([left, .31, .43, .488])
    ax.imshow(image, origin='lower', extent=(-5.0625, 5.0625, -5.0625, 5.0625),
              cmap='magma', vmin=-0.65, vmax=1.8, aspect='auto', interpolation='nearest')
    ax.plot([2.25, 4.25], [-4.25, -4.25], lw=2, color='white')
    ax.text(3.25, -4, '2″', size=12, ha='center', color='white')
    ax.set_axis_off()
    base = fig.add_axes([left, .342, .43, .42])
    base.set_axis_off()
    for pos in (-1, 1):
        base.plot([0, 0], [1.25 * pos, 1.65 * pos], lw=1.1, color='white')
        base.plot([1.25 * pos, 1.65 * pos], [0, 0], lw=1.1, color='white')
    base.set(xlim=(-5, 5), ylim=(-5, 5))

    ax = fig.add_axes([left, .142, .43, .128], facecolor=PAPER)
    controls = np.array([float(r['score']) for r in scores[1:]])
    ax.axhline(0, color='#b6c6bd', lw=1)
    ax.scatter(controls, np.zeros(len(controls)), s=38, c='#8c6336', alpha=.4, edgecolors='none')
    ax.scatter(value, 0, s=90, c=TEAL, zorder=3)
    ax.text(value, .33, f'{value:.2f}', ha='center', color=TEAL, size=13, weight='bold')
    ax.text(np.median(controls), .33, '40 controls', ha='center', color='#825626', size=12)
    ax.set(xlim=(-.12, 2.12), ylim=(-.36, 1.0), yticks=[], xticks=[0, .5, 1, 1.5, 2])
    ax.tick_params(axis='x', colors=INK, length=0, labelsize=10, pad=2)
    for spine in ax.spines.values():
        spine.set_visible(False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    args = parser.parse_args()
    fig = plt.figure(figsize=(12, 10.58), facecolor=PAPER)
    fig.text(.055, .932, 'Following two paths across the sky', fontsize=26, color=INK, weight='bold')
    fig.text(.055, .887, 'Pan-STARRS 1  /  Mean signal aligned on each fitted path', fontsize=15, color=TEAL)
    panel(fig, .055, 'C023', args.cache)
    panel(fig, .515, 'C024', args.cache)
    fig.text(.055, .055, 'Best mean score per path  ·  Same colour scale in both panels  ·  North up, east left',
             color=TEAL, size=13)
    fig.savefig(HERE / 'signal.png', dpi=140, metadata={'Software': 'Grokagora'})
