# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1", "matplotlib==3.11.2"]
# ///
"""Plot early and late matched-filter curves at the locked August anchor."""

import csv

import matplotlib
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

from coda import BEGIN, template
from fetch import ROOT
from signal_a7 import RATE, START, station_curve, templates

matplotlib.use("Agg")
INK, GRAY = "#192D42", "#4A6073"
EARLY, LATE = "#14629F", "#B24B17"


def main():
    with (ROOT / "earlier/results.csv").open() as source:
        lead, = [r for r in csv.DictReader(source)
                 if r["kind"] == "unlisted" and r["three_stations"] == "1"]
    anchor = round(float(lead["anchor_s"]) * RATE)
    offset = np.arange(-12 * RATE, 12 * RATE + 1)
    stack, _ = templates()
    fig, grid = plt.subplots(2, 2, figsize=(11, 6.7))
    fig.subplots_adjust(left=.077, right=.965, top=.758, bottom=.142, hspace=.51, wspace=.17)
    fig.text(.044, .925, "A7 repeat candidate  ·  9 August 1975", color=INK, fontsize=21, weight="bold")
    fig.text(.044, .869, "Four Apollo stations at the 14:49:15.5 UTC alignment. Both windows use the same lag.",
             fontsize=11.4, color=GRAY)
    legend = [Line2D([0], [0], color=c, linewidth=2) for c in (EARLY, LATE)]
    fig.legend(legend, ["120–600 s", "660–1,140 s"], ncols=2, loc="upper right",
               bbox_to_anchor=(.973, .973), frameon=False, labelcolor=INK, fontsize=10)
    for ax, station in zip(grid.flat, ("15", "16", "12", "14"), strict=True):
        x = offset / RATE
        a = station_curve(lead["day"], station, stack[station])[anchor + offset]
        b = station_curve(lead["day"], station, template(station))
        b = b[anchor + (BEGIN - START) * RATE + offset]
        head = max(np.max(a), np.max(b))
        ax.axvline(0, color=GRAY, lw=1, ls="--", alpha=.6)
        ax.axhline(0, color="#B5C5D0", lw=.65)
        for y, color in ((a, EARLY), (b, LATE)):
            ax.plot(x, y, color=color, lw=1.35)
            ax.scatter(0, y[len(offset) // 2], s=21, color=color, edgecolors="white", lw=.7, zorder=3)
        ax.set_xlim(-12, 12)
        ax.set_ylim(min(a.min(), b.min()) - 1, head + 1.5)
        ax.set_title(f"Apollo {station}", loc="left", fontsize=12, weight="bold", color=INK)
        ax.text(1, 1.04, "Screen" if station in ("15", "16") else "Follow-up", color=GRAY,
                ha="right", fontsize=10, transform=ax.transAxes)
        ax.set_xticks(np.arange(-12, 13, 4))
        ax.tick_params(length=0, pad=5, labelsize=9, colors=GRAY)
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#E0E7ED", linewidth=.65)
    fig.text(.52, .059, "Seconds from the frozen alignment", ha="center", color=INK, fontsize=11)
    fig.text(.017, .45, "Robust daily score", ha="center", va="center", rotation=90, color=INK, fontsize=11)
    fig.savefig(ROOT / "alignment.png", dpi=150, facecolor="white")


if __name__ == "__main__":
    main()
