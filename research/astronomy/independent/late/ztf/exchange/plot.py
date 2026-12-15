"""Render the displacement scan and show the effect of searching all comparison fields."""

from check import HERE, decision, read

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

INK, MUTED, COPPER = "#103e3e", "#466a67", "#b25220"
mpl.rcParams.update({"font.family":"DejaVu Sans", "text.color":INK, "axes.labelcolor":INK,
                     "xtick.color":MUTED, "ytick.color":MUTED, "font.size":11})
fig = plt.figure(figsize=(9, 8), dpi=190, facecolor="#fffbf2")
fig.text(.065, .932, "Testing motion in paired images", fontsize=21, weight="bold")
fig.text(.065, .886, "C024   /   22 Palomar image pairs   /   2024–2026", fontsize=12, color=MUTED)
ax = fig.add_axes([.09, .383, .458, .465])
ax.set_facecolor("none")
grid = np.full((49,49), np.nan)
for row in read("target"):
    a,b = (int(round(20*float(row[k]))) for k in ("a","b"))
    grid[b+24,a+24] = float(row["contrast"])
colors = LinearSegmentedColormap.from_list("directions", ["#20517c","#8bbac8","#f4f4e9","#eabb81","#b73c0f"])
im = ax.imshow(grid, origin="lower", extent=(-1.225,1.225,-1.225,1.225), cmap=colors,
               vmin=-5.6, vmax=5.6, interpolation="none")
ax.scatter([1], [-.05], marker="o", facecolor="none", edgecolor=INK, s=178, linewidth=1.5)
ax.scatter([1], [0], color="white", marker="+", s=70, linewidth=1.5)
ax.set(xlabel="Along forecast", ylabel="Across forecast", xticks=[-1,0,1], yticks=[-1,0,1])
ax.tick_params(length=0)
ax.text(0,0,"Outside\nsearch", ha="center",va="center", fontsize=10, color=MUTED)
ax.spines[:].set_visible(False)
fig.text(.609,.766,"5.51",fontsize=32,weight="bold", color=COPPER)
fig.text(.609,.724,"Best paired score",fontsize=12,weight="bold")
fig.text(.609,.666,"The fitted displacement has\n1.00 along the forecast and\n−0.05 across it.",va="top",linespacing=1.55)
fig.text(.609,.515,"The forecast sits at (1, 0).\nExchanging the dates\nreverses the raw score.",va="top",color=MUTED, linespacing=1.55)
cb = fig.colorbar(im,cax=fig.add_axes([.612,.375,.303,.019]),orientation="horizontal",ticks=[-5,0,5])
cb.outline.set_visible(False)
cb.ax.tick_params(length=0,labelsize=9)
fig.text(.065,.265,"Peak score after the same search on every path", fontsize=13, weight="bold")
strip = fig.add_axes([.22,.107,.702,.13],facecolor="none")
for y, name in enumerate(("calibrated","tracks")):
    target, controls = decision(read(name))
    x = sorted(float(r["peak"]) for r in controls)
    strip.axhline(y, color="#d7dfd7", linewidth=.9,zorder=0)
    strip.scatter(x, y+0.16*np.sin(np.arange(len(x))*2.4),color="#438786",s=20,alpha=.67,linewidth=0)
    strip.scatter(float(target["peak"]),y,marker="D",s=71,color=COPPER)
strip.set(xlim=(1.15,5.75),ylim=(-.53,1.52),xticks=[2,3,4,5],yticks=[0,1],yticklabels=["Calibrated","Original"])
strip.tick_params(length=0,labelsize=10)
strip.spines[:].set_visible(False)
fig.text(.07,.029,"●  80 comparison paths",color="#297574",fontsize=10)
fig.text(.385,.029,"◆  C024",color=COPPER,fontsize=10)
fig.text(.59,.029,"Scores are empirical contrasts.",color=MUTED,fontsize=10)
fig.savefig(HERE / "displacement.png")
