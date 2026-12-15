"""Show the first 100 kyr and the angular coverage of all 10 Myr."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
fig, axes = plt.subplots(2, 2, figsize=(10, 5), width_ratios=(4, 1), sharey=True)
fig.subplots_adjust(left=0.09, right=0.98, top=0.84, bottom=0.14, hspace=0.34, wspace=0.04)
fig.text(.09, .93, "Modeled motion relative to Neptune", size=18, weight="bold", color="#163944")
fig.text(.09, .875, "First 100,000 years", color="#334f5a")
fig.text(.816, .875, "Full 10 million years", color="#334f5a", ha="left", size=10)

for i, (name, ratio, color) in enumerate([("C023", "3:2", "#006e70"), ("C024", "3:1", "#ae5518")]):
    data = np.load(HERE / f".raw/{name}-0.5-10.npz")
    angle = data["nominal"]
    select = data["year"] <= 100_000
    for ax in axes[i]:
        ax.set_ylim(0, 360)
        ax.set_yticks([0, 90, 180, 270, 360], [f"{v}°" for v in range(0, 361, 90)])
        ax.grid(axis="y", color="#dce4e7", linewidth=.7)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelcolor="#455968", labelsize=9)
    ax, hist = axes[i]
    ax.scatter(data["year"][select] / 1000, angle[select], s=2.2, color=color, linewidths=0)
    ax.set_xlim(0, 100)
    ax.set_ylabel(f"{name}   {ratio}", color=color, fontweight="bold", labelpad=8)
    hist.hist(angle, bins=np.arange(0, 361, 5), orientation="horizontal", color=color, zorder=2)
    hist.set_xticks([0, 3000, 6000] if i == 0 else [0, 750, 1500])
axes[1, 0].set_xlabel("Thousands of years from the fit epoch", color="#334f5a")
axes[1, 1].set_xlabel("Samples per 5° bin", color="#334f5a")
fig.savefig(HERE / "angles.png", dpi=170)
