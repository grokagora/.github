# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["matplotlib==3.11.2", "numpy==2.5.5"]
# ///
"""Draw the first 16 seconds and display-window statistics from the public traces."""

import json
from pathlib import Path

import matplotlib
import numpy as np
from matplotlib.lines import Line2D

matplotlib.use("Agg")
from matplotlib import pyplot as plt

HERE = Path(__file__).resolve().parent
INK = "#162d42"
SUB = "#486276"
BLUE = "#005e9a"
AMBER = "#b45019"
GRID = "#dbe6ea"


def main():
    data = json.loads((HERE / "waveforms.json").read_text())
    fig = plt.figure(figsize=(11.6, 6.8), facecolor="white")
    fig.text(.04, .922, "A74 candidate  ·  11 March 1976", fontsize=21, weight="bold", color=INK)
    fig.text(.04, .867, "Five Apollo instruments at the 23:23:08.875 UTC alignment",
             fontsize=12, color=SUB)
    legend = [Line2D([0], [0], color=c, lw=2.2) for c in (BLUE, AMBER)]
    fig.legend(legend, ["Candidate", "A74 template"], ncols=2, loc="upper right",
               bbox_to_anchor=(.964, .962), frameon=False, labelcolor=INK, fontsize=11)
    fig.text(.04, .777, "Instrument", fontsize=11, weight="bold", color=SUB)
    fig.text(.187, .777, "First 16 seconds of the comparison", fontsize=11, weight="bold", color=SUB)
    fig.text(.945, .777, "8-min r", ha="right", fontsize=11, weight="bold", color=SUB)
    for i, row in enumerate(data["stations"]):
        y = .64 - i*.115
        fig.text(.04, y+.055, f"Apollo {row['station'][1:]}", fontsize=12, color=INK, weight="bold")
        fig.text(.04, y+.024, row["channel"], fontsize=10, color=SUB)
        fig.text(.945, y+.043, f"{row['correlation']:.3f}", fontsize=13, ha="right", color=INK)
        ax = fig.add_axes((.187, y, .65, .108))
        hz = row["rate_hz"]
        t = np.arange(16*hz+1)/hz
        for key, color in (("template", AMBER), ("candidate", BLUE)):
            ax.plot(t, row[key][:len(t)], color=color, lw=1.15, alpha=.92)
        ax.set_xlim(0, 16)
        ax.set_yticks([])
        ax.set_xticks(np.arange(0, 17, 2))
        ax.tick_params(length=0, labelbottom=i==4, labelsize=10, colors=SUB)
        ax.axhline(0, color=GRID, lw=.8, zorder=-1)
        ax.grid(axis="x", color=GRID, lw=.7)
        ax.spines[:].set_visible(False)
        if i == 4:
            ax.set_xlabel("Seconds from the start of the 120–600 s window", color=SUB, fontsize=10)
    fig.text(.04, .042, "Each trace has unit RMS over eight minutes. The gravimeter trace uses its measured +0.1875 s offset.",
             fontsize=10, color=SUB)
    fig.savefig(HERE / "waveforms.png", dpi=165)


if __name__ == "__main__":
    main()
