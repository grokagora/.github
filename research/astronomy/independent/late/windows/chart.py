"""Draw the predicted motion on older Pan-STARRS fields at one scale."""

import matplotlib.pyplot as plt
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from matplotlib.patches import Ellipse
from scipy.ndimage import map_coordinates

from sky import HERE, CACHE, read, filtered, transform

PAPER, INK, TEAL = '#fffdf8', '#103f3d', '#19685d'


def panels():
    forecast = read(HERE / 'forecast.csv')
    records = read(HERE / 'windows.csv')
    dates = ['2026-12-29', '2026-12-30']
    fig = plt.figure(figsize=(11, 7.6), facecolor=PAPER)
    fig.text(.04, .902, 'C024   /   Where to look in December 2026', size=24, weight='bold', color=INK)
    fig.text(.041, .836, 'Predicted for Subaru at Maunakea     ·     Older Pan-STARRS r-band fields     ·     UTC',
             size=14, color=TEAL)
    mids = []
    for i, date in enumerate(dates):
        window, = [r for r in records if r['site'] == 'T09' and r['start'][:10] == date and r['clear'] == '1']
        start, mid, stop = [r for r in forecast if r['site'] == 'T09' and r['utc'][:10] == date]
        ra, dec = float(mid['ra_deg']), float(mid['dec_deg'])
        mids.append(SkyCoord(ra, dec, unit='deg'))
        cos = np.cos(np.radians(dec))
        north, west = np.mgrid[-18:18:289j, -18:18:289j]
        data, header = fits.getdata(CACHE / f'{date}-r.fits', header=True)
        x, y = transform(header).world_to_pixel_values(ra - west / (3600 * cos), dec + north / 3600)
        values = map_coordinates(filtered(data), [y, x], order=1, mode='constant', cval=np.nan)
        left = .043 + .484 * i
        ax = fig.add_axes([left, .153, .43, .622])
        ax.imshow(values, origin='lower', cmap='magma', interpolation='nearest',
                  extent=(-18.0625, 18.0625, -18.0625, 18.0625), vmin=-3, vmax=14)
        ax.set_axis_off()
        ax.text(-16.5, 14.8, f'{date[-2:]} Dec     {start["utc"][11:]}–{stop["utc"][11:]}',
                color='white', size=15, weight='bold')
        shape = Ellipse((0, 0), 6 * float(mid['major_arcsec']), 6 * float(mid['minor_arcsec']),
                        angle=np.degrees(np.arctan2(float(mid['axis_north']), -float(mid['axis_east']))),
                        ec='white', fill=False, lw=1.25, ls='--')
        ax.add_patch(shape)
        endpoints = [(-(float(row['ra_deg']) - ra) * 3600 * cos,
                      (float(row['dec_deg']) - dec) * 3600) for row in (start, stop)]
        ax.annotate('', xy=endpoints[1], xytext=endpoints[0],
                    arrowprops=dict(color='#6bf4ca', arrowstyle='-|>', lw=2, shrinkA=0, shrinkB=0))
        ax.text(0, -4.1, f"{window['motion']}″", ha='center', color='#6bf4ca', weight='bold', size=14)
        ax.plot([11, 16], [-15.5, -15.5], color='white', lw=2)
        ax.text(13.5, -14.6, '5″', color='white', ha='center', size=11)
        ax.text(-16.5, -15.6, f'{ra:.6f}°   +{dec:.6f}°', color='white', size=12, family='monospace')
    shift = mids[0].separation(mids[1]).arcsec
    fig.text(.043, .092, f'Each arrow shows two hours of predicted motion. The midpoints are {shift:.1f}″ apart.',
             color=INK, size=14)
    fig.text(.043, .049, 'Dashed ellipse = three formal standard deviations at midpoint. North is up and east is left.',
             color=TEAL, size=13)
    fig.savefig(HERE / 'chart.png', dpi=160, metadata={'Software': 'Grokagora'})
    plt.close(fig)


if __name__ == '__main__':
    panels()
