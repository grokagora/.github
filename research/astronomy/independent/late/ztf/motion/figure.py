"""Show the two held-out filtered stacks and every comparison score."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from run import BASE, GRID, TARGET, basis

HERE = Path(__file__).resolve().parent
PAPER = "#FFFAF1"
INK = "#083B3C"
RUST = "#B34812"
OCEAN = "#277E80"
PALETTE = LinearSegmentedColormap.from_list(
    "contrast", ["#24555C", "#84B2B4", PAPER, "#FFCA88", "#DF6424", "#852807"]
)


def read(name):
    with (HERE / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def stack(rows, fit):
    axis = np.arange(-12, 12.01, .25)
    dx, dy = np.meshgrid(axis[::-1], axis)
    grid = np.column_stack((dx.ravel(), dy.ravel()))
    signal = np.zeros(len(grid))
    norm = np.zeros(len(grid))
    for row, matrix in zip(rows, basis(rows, 59765), strict=True):
        frame = BASE["Frame"](row)
        sample = frame.sample(grid + matrix @ fit)
        w = float(row["weight"])
        valid = np.isfinite(sample)
        signal[valid] += w * sample[valid]
        norm[valid] += w*w
    return (signal / np.sqrt(norm)).reshape(dx.shape)


def render():
    scores = read("primary.csv")
    if len(scores) != len(GRID):
        raise ValueError("Incomplete score table")
    rows = [r for r in read("manifest.csv") if r["year"] <= "2023"]
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                         "axes.facecolor": PAPER, "xtick.color": INK})
    fig = plt.figure(figsize=(10, 8), facecolor=PAPER)
    fig.text(.055, .947, "GROKAGORA     /     ASTRONOMY                                     PALOMAR    ·    2021–2023",
             fontsize=10, color=OCEAN, fontweight="bold")
    fig.text(.055, .875, "Predicting C024 on dates held back", fontsize=24, fontweight="bold")
    fig.text(.055, .828, "Each half of 286 ZTF images predicts where to look in the other half.", fontsize=13)
    for i, left in enumerate((.055, .529)):
        subset = [r for r in rows if r["fold"] == str(i)]
        fit = np.array([float(scores[TARGET][f"{k}{1-i}"]) for k in "ENuvp"])
        image = stack(subset, fit)
        ax = fig.add_axes([left, .385, .416, .365])
        ax.set_title(f"Test on {'AB'[i]}   /   fit on {'BA'[i]}     ·     {len(subset)} images", fontsize=11, loc="left")
        ax.imshow(image, origin="lower", extent=[12.125, -12.125, -12.125, 12.125],
                  cmap=PALETTE, vmin=-4, vmax=6, interpolation="nearest")
        ax.set(xlim=(12, -12), ylim=(-10.5, 10.5))
        for sign in (-1, 1):
            ax.plot([2.5*sign, 4*sign], [0, 0], color=INK, lw=1.2)
            ax.plot([0, 0], [2.5*sign, 4*sign], color=INK, lw=1.2)
        ax.set_axis_off()
        ax.plot([10.8, 5.8], [-9, -9], color=INK, lw=2)
        ax.text(5.1, -9, "5″", va="center", color=INK, fontsize=11)
    fig.text(.055, .342, "Crosshairs mark predictions. Orange shows excess light in the filtered images.", fontsize=11)
    fig.text(.055, .283, "Held-out scores", fontsize=14, fontweight="bold")
    fig.text(.43, .283, "●   120 comparison paths", fontsize=10, color=OCEAN)
    fig.text(.79, .283, "◆   C024", fontsize=10, color=RUST)
    ax = fig.add_axes([.116, .106, .803, .144])
    for i, label in enumerate(("A", "B")):
        values = np.array([float(r[f"held{i}"]) for r in scores])
        y = 1-i
        ax.text(-3.65, y, label, fontsize=11, fontweight="bold", va="center")
        ax.hlines(y, -3, 10.5, color="#D9DCD1", lw=.85, zorder=0)
        ax.scatter(np.delete(values, TARGET), y + np.random.default_rng(i).uniform(-.19, .19, len(values)-1),
                   s=12, c=OCEAN, alpha=.68, linewidths=0)
        ax.scatter(values[TARGET], y, s=80, marker="D", c=RUST, edgecolors=PAPER)
        ax.text(values[TARGET]+.33, y, f"{values[TARGET]:.2f}", va="center", fontsize=11, color=RUST)
    ax.set(yticks=[], xticks=range(-2, 11, 2), xlim=(-3, 10.8), ylim=(-.55, 1.55))
    ax.tick_params(length=0, labelsize=10)
    for edge in ax.spines.values():
        edge.set_visible(False)
    fig.text(.055, .032, "Scores compare paths in this field. Identification of the object remains open.", fontsize=10)
    fig.savefig(HERE / "prediction.png", dpi=180)


if __name__ == "__main__":
    render()
