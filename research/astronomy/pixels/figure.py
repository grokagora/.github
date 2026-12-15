"""Plot the same sky grid for the two October exposures."""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, map_coordinates

from run import ROOT, offset

with (ROOT / "peaks.csv").open() as source:
    _, first, second = csv.DictReader(source)
origin = (float(first["peak_ra"]), float(first["peak_dec"]))
mint, ink = "#016c63", "#112d36"
fig = plt.figure(figsize=(10.8, 6.35), facecolor="#f9faf7")
fig.text(.055, .917, "Possible earlier observations of C023", size=22, weight="bold", color=ink)
fig.text(.055, .857, "25 October 2017    /    DECam r band    /    15.43 min between exposure midpoints",
         size=12, color="#50666d")
for i, (row, clock, stem) in enumerate([(first, "06:00:36", "055950"), (second, "06:16:01", "061502")]):
    path = Path(sys.argv[1]) / f"c4d_171025_{stem}_ooi_r_v1.fits.fz"
    data, header = fits.getdata(path, header=True)
    smoothed = gaussian_filter(data.astype(float), header["FWHM"] / 2.35482)
    smoothed -= np.median(smoothed)
    smoothed /= 1.4826 * np.median(abs(smoothed))
    west = np.linspace(-4.5, 10.5, 460)
    north = np.linspace(-4.1, 7.9, 368)
    ra, dec = np.meshgrid(origin[0] - west / (3600 * np.cos(np.deg2rad(origin[1]))),
                          origin[1] + north / 3600)
    x, y = WCS(header).world_to_pixel_values(ra, dec)
    grid = map_coordinates(smoothed, [y, x], order=1)
    ax = fig.add_axes([.055 + .455 * i, .186, .435, .6])
    ax.set_title(f"{clock} UTC", loc="left", size=12, color=mint, fontweight="bold", pad=9)
    ax.set_title(f"Exposure {row['exposure']}", loc="right", size=10, color=ink, pad=9)
    ax.imshow(grid, extent=(west[0], west[-1], north[0], north[-1]), origin="lower",
              vmin=-2.3, vmax=13, cmap="magma", interpolation="nearest")
    ax.set_axis_off()
    for lo, hi in [(-2.2, -1.05), (1.05, 2.6)]:
        ax.plot([0, 0], [lo, hi], lw=1.35, ls=(0, (2, 1.8)), color="white")
    for xkey, label in [("peak", "Candidate"), ("ref", "Neighbor")]:
        point = float(row[xkey + "_ra"]), float(row[xkey + "_dec"])
        east, up = offset(point, origin)
        ax.text(-east, up + (1.34 if xkey == "ref" else -2.95), label,
                color="white", ha="center", size=10)
    ax.plot([6.8, 8.8], [-2.9, -2.9], lw=2, color="white")
    ax.text(7.8, -2.41, "2″", color="white", ha="center", size=10)
fig.text(.055, .128, "The dashed line marks the first position. The candidate moves 1.05″ across the sky grid.",
         size=11.6, color=ink)
fig.text(.055, .084, "The neighboring peak shifts 0.19″. Both panels use the same local noise scale. North is up and east is left.",
         size=10, color=ink)
fig.text(.055, .034, "Grokagora   /   DECaLS 2014B-0404 · Blanco 4 m · CTIO · NSF NOIRLab · Astro Data Lab",
         size=9, color="#587178")
fig.savefig(ROOT / "motion.png", dpi=146)
