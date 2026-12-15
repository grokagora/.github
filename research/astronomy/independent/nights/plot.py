"""Show all nightly decisions and the two late-2025 fields on a fixed sky grid."""

from datetime import date

import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits
from scipy.ndimage import map_coordinates

from measure import CACHE, HERE, decam, filtered, records, sky, transform

INK, TEAL, PAPER = '#103f3d', '#19685d', '#fffdf8'
AMBER, GRAY = '#a54c13', '#536465'
META = {'Software': 'Grokagora'}


def scores():
    fig = plt.figure(figsize=(10, 10.5), facecolor=PAPER)
    fig.text(.046, .928, 'C024   /   17 more nights', color=INK, fontsize=28, weight='bold')
    fig.text(.047, .88, 'DECam     ·     27 exposures     ·     7 nights pass the image test', color=TEAL, size=16)
    ax = fig.add_axes([.046, .057, .92, .775], xlim=(-8.0, 23), ylim=(17.85, -1.5))
    ax.set_axis_off()
    for x, label in [(-8, 'UTC DATE'), (0, 'SCORE'), (6, 'THRESHOLD 6'), (17.7, 'DECISION')]:
        ax.text(x, -1, label, size=13, color=TEAL, fontfamily='monospace',
                ha='center' if x == 6 else 'left')
    ax.axvline(6, ymin=.027, ymax=.937, color=INK, lw=1.4, linestyle=(0, (3, 3)))
    ax.axhline(6.88, color='#c9d2c7', lw=1)
    for i, row in enumerate(records('nights.csv')):
        y = i + .75 * (i >= 7)
        score = float(row['score'])
        state = row['result']
        color, mark, label = {
            'supported': (TEAL, 'o', 'Pass'), 'fixed': (AMBER, 'X', 'Fixed sky'),
            'weak': (GRAY, 'o', 'Below 6'), 'weak+frames': (GRAY, 'o', 'Below 6')
        }[state]
        day = date.fromisoformat(row['date'])
        ax.text(-8, y, day.strftime('%d %b %Y'), size=15, color=INK, va='center')
        ax.plot([0, score], [y, y], color=color, lw=3, alpha=.62, solid_capstyle='round')
        ax.plot(score, y, marker=mark, ms=10, color=color, markeredgecolor=PAPER)
        ax.text(score + .55, y, f'{score:.2f}', color=color, va='center', size=14, backgroundcolor=PAPER)
        ax.text(17.7, y, label, color=color, va='center', size=15,
                weight='bold' if state in ('supported', 'fixed') else 'normal')
    fig.text(.046, .033, 'Two peaks overlap sources in older images and fail the test.', color=TEAL, size=14)
    fig.savefig(HERE / 'scores.png', dpi=160, metadata=META)
    plt.close(fig)


def fields():
    fig = plt.figure(figsize=(10, 10.4), facecolor=PAPER)
    fig.text(.047, .936, 'C024   /   The 2025 fields', color=INK, size=25, weight='bold')
    for j, title in enumerate(('DECam', 'Older Pan-STARRS stack')):
        fig.text(.353 + j * .417, .885, title, size=15, color=TEAL, ha='center')
    north, west = np.mgrid[-6:6:121j, -6:6:121j]
    for i, (exp, label) in enumerate([('1421630', '30 Sep'), ('1429600', '27 Oct')]):
        row, = [r for r in records('predictions.csv') if r['expnum'] == exp]
        band = row['band']
        path = CACHE / 'ps1' / f"{row['utc_mid'][:10]}-{band}.fits"
        data, header = fits.getdata(path, header=True)
        px, py = transform(header).world_to_pixel_values(*sky(row, -west, north))
        stack = map_coordinates(filtered(data), [py, px], order=1, mode='constant', cval=np.nan)
        fig.text(.024, .681 - .396 * i, label, size=15, color=INK, weight='bold')
        fig.text(.024, .651 - .396 * i, f'{band} band', size=14, color=TEAL)
        for j, values in enumerate((decam(row)(-west, north), stack)):
            ax = fig.add_axes([.156 + j * .417, .488 - i * .396, .394, .38])
            ax.imshow(values, origin='lower', cmap='magma', interpolation='nearest',
                      extent=(-6.05, 6.05, -6.05, 6.05), vmin=-3, vmax=11)
            for sign in (-1, 1):
                line = np.array([1.5, 2.2]) * sign
                ax.plot(line, [0, 0], color='white', lw=1.2)
                ax.plot([0, 0], line, color='white', lw=1.2)
            ax.plot([3.2, 5.2], [-5.2, -5.2], color='white', lw=2)
            ax.text(4.2, -4.85, '2″', size=12, ha='center', color='white')
            ax.set_axis_off()
    fig.text(.047, .036, 'Crosshairs mark the forecast. Each row shows the same sky, north up and east left.',
             color=TEAL, size=13)
    fig.savefig(HERE / 'fields.png', dpi=160, metadata=META)
    plt.close(fig)


if __name__ == '__main__':
    scores()
    fields()
