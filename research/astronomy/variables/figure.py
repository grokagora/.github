"""Show the two proposed eclipse interpretations using the frozen timings."""

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from diagnostics import profiles
from measure import measure, predictions, sectors, stamp
from model import observations

COLORS = ("#006d77", "#b5471f")
INK = "#143340"


def panels(axes, row):
    t, d = next((t, d) for oid, t, d in observations() if oid == int(row["oid"]))
    p = float(row["period_day"])
    epoch = float(row["primary_hmjd"])
    data = {s: stamp(row, s) for s in sectors(row)}
    stacks = []
    for k, kind in enumerate(("primary", "secondary")):
        _, sample, _, stack = measure(row, data, kind)
        stacks.append(stack)
        zero = epoch + k * p * float(row["second_phase"])
        hours = 24 * ((t - zero + .5 * p) % p - .5 * p)
        select = abs(hours) <= 4
        axes[0].scatter(hours[select], d[select], s=12, color=COLORS[k], lw=0, alpha=.78)
        pair = list(profiles(data, sample))
        x = np.concatenate([r[1] for r in pair])
        y = np.concatenate([r[2] for r in pair])
        b = np.arange(-3.75, 4, .5)
        med = np.array([np.median(y[abs(x - middle) < .25]) for middle in b])
        axes[1].plot(b, med, "o-", color=COLORS[k], markersize=4, lw=1.6, label=kind.title())
    for ax in axes[:2]:
        ax.axvline(0, lw=1, color="#c6d0d6", zorder=-1)
        ax.axhline(0, lw=1, color="#c6d0d6", zorder=-1)
        ax.set_xlim(-4.05, 4.05)
        ax.set_xticks(np.arange(-4, 5, 2))
        ax.invert_yaxis()
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelcolor="#455968", labelsize=10, pad=5)
    axes[0].set_ylabel("Dimming (mag)", color=INK)
    axes[1].set_ylabel("Missing flux (e⁻/s)", color=INK)
    ax = axes[2]
    image = np.mean(stacks, axis=0)
    ax.imshow(image, origin="lower", cmap="inferno", interpolation="nearest")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines[:].set_visible(False)
    ax.add_patch(plt.Rectangle((4.5, 4.5), 1, 1, edgecolor="#69fff1", fill=False, lw=1.7))


if __name__ == "__main__":
    fig, grid = plt.subplots(2, 3, figsize=(11, 6.3), width_ratios=(1.5, 1.5, 1))
    fig.subplots_adjust(left=.085, right=.985, bottom=.105, top=.765, wspace=.34, hspace=.56)
    fig.text(.028, .925, "TESS saw dips when the ZTF fit predicted them", color=INK,
             fontsize=19, weight="bold")
    for x, name in zip((.084, .445, .825), ("ZTF  ·  r band", "TESS  ·  30-minute bins", "TESS difference"), strict=True):
        fig.text(x, .858, name, fontsize=12, weight="bold", color=INK)
    for i, row in enumerate(predictions()[1:]):
        panels(grid[i], row)
        fig.text(.084, .788 - i * .402, f"TIC {row['tic']}    /    {float(row['period_day']):.5f} d model",
                 fontsize=11, color=INK)
    grid[0, 1].legend(frameon=False, loc="upper right", ncol=2, bbox_to_anchor=(1.04, 1.30),
                      handlelength=1, columnspacing=.7, fontsize=10)
    for ax in grid[1, :2]:
        ax.set_xlabel("Hours from predicted center", color=INK, labelpad=7)
    grid[1, 2].set_xlabel("Target pixel outlined", color=INK, labelpad=25)
    fig.savefig(HERE / "eclipses.png", dpi=155)
