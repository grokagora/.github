"""Draw the three measured stacks and ranks with identical sky and score scales."""

import csv
import runpy
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle

HERE = Path(__file__).resolve().parent
STUDY = runpy.run_path(str(HERE / 'measure.py'))
PAPER, INK, TEAL, AMBER = '#fffdf8', '#103f3d', '#19685d', '#a54c13'


def table(name):
    with (HERE / name).open() as stream:
        return list(csv.DictReader(stream))


def stack(summary):
    used = {r['expid'] for r in table('frames.csv') if r['status'] == 'ok'}
    rows = [r for r in table('forecast.csv') if r['year'] == summary['year']]
    north, west = np.mgrid[-9:9:145j, -9:9:145j]
    offsets = np.column_stack((-west.ravel(), north.ravel()))
    values = np.full((len(rows), *north.shape), np.nan)
    weights = np.array([float(r['weight']) for r in rows])
    for i, row in enumerate(rows):
        if row['expid'] in used:
            frame = STUDY['Frame'](row)
            values[i] = frame.sample(offsets).reshape(north.shape)
    raw = STUDY['coadd'](values, weights, weights @ weights)
    scaled = (raw - float(summary['median'])) / float(summary['scatter'])
    if abs(scaled[72, 72] - float(summary['center'])) > 1e-6:
        raise ValueError('Forecast score mismatch')
    return scaled


def draw():
    summaries = table('summary.csv')
    controls = [r for r in table('tracks.csv') if r['peak'] and (r['east'], r['north']) != ('0', '0')]
    peaks = [float(r['peak']) for r in summaries + controls if r['peak']]
    low = min(-2, np.floor(min(peaks)))
    high = max(6, np.ceil(max(peaks)))
    fig = plt.figure(figsize=(10.5, 11.5), facecolor=PAPER)
    fig.text(.05, .94, 'C024   /   Three years of ZTF images', color=INK, size=24, weight='bold')
    fig.text(.05, .901, 'The same orbital prediction in each year     ·     64 selected exposures per year',
             color=TEAL, size=14)
    fig.text(.05, .837, 'Aligned images', color=INK, size=16, weight='bold')
    fig.text(.352, .837, 'Peak scores', color=INK, size=16, weight='bold')
    fig.text(.546, .837, '◆  C024', color=AMBER, size=14)
    fig.text(.698, .837, '●  Comparison paths', color=TEAL, size=14)
    for i, row in enumerate(summaries):
        y = .603 - i * .251
        year = row['year']
        if not row['peak']:
            fig.text(.05, y + .111, year, size=17, weight='bold', color=INK)
            fig.text(.355, y + .111, 'Insufficient coverage', size=17, weight='bold', color=INK)
            fig.text(.355, y + .059, f"{row['count']} of 64 images usable at the forecast center",
                     color=TEAL, size=14)
            continue
        score = float(row['peak'])
        ax = fig.add_axes([.05, y, .23, .21])
        ax.imshow(stack(row), origin='lower', cmap='magma', interpolation='nearest',
                  extent=(-9.0625, 9.0625, -9.0625, 9.0625), vmin=-3, vmax=7)
        ax.add_patch(Circle((0, 0), 1.5, fc='none', ec='white', lw=1.15))
        ax.text(-8, 6.4, year, color='white', size=15, weight='bold')
        ax.plot([4, 8], [-7.3, -7.3], color='white', lw=2)
        ax.text(6, -6.5, '4″', color='white', size=10, ha='center')
        ax.set_axis_off()
        ax = fig.add_axes([.36, y + .048, .585, .113], xlim=(low - .4, high + .4), ylim=(-1.1, 1.1))
        ax.set_facecolor(PAPER)
        for side in ['top', 'left', 'right']:
            ax.spines[side].set_visible(False)
        ax.spines['bottom'].set_color('#9eb9b1')
        ax.set_yticks([])
        ax.set_xticks(np.arange(low, high + 1, 1 if high - low <= 11 else 2))
        ax.tick_params(length=0, colors=TEAL, pad=5, labelsize=12)
        others = sorted(float(r['peak']) for r in controls if r['year'] == year)
        if len(others) != int(row['controls']):
            raise ValueError('Control count changed')
        jitter = ((np.arange(len(others)) * 0.61803398875) % 1 - .5) * 1.32
        ax.scatter(others, jitter, s=24, color=TEAL, alpha=.58, lw=0)
        ax.axvline(5, color=INK, ls='--', lw=1.3)
        ax.scatter([score], [0], color=AMBER, ec=PAPER, marker='D', s=140, lw=1.25, zorder=4)
        fig.text(.354, y + .186, f'{year}    {score:.2f}', color=INK, weight='bold', size=16)
        n = int(row['controls_at_least'])
        fig.text(.946, y + .186, f'{n} of {len(others)} as high or higher', ha='right', color=TEAL, size=13)
    fig.text(.05, .049, 'The circle marks the 1.5″ search radius. A pass requires at least 5 and a lead over every control.',
             color=TEAL, size=12)
    fig.savefig(HERE / 'stacks.png', dpi=160, metadata={'Software': 'Grokagora'})
    plt.close(fig)


if __name__ == '__main__':
    draw()
