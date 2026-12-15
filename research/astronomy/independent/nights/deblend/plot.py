"""Matched-filter response on a common 10-arcsecond grid."""

import matplotlib.pyplot as plt
import numpy as np

from frames import HERE
from model import Model, interpolation
from motion import grid

INK, TEAL, PAPER = "#103f3d", "#19685d", "#fffdf8"


def fields(sets):
    fig = plt.figure(figsize=(11, 8.6), facecolor=PAPER)
    fig.text(.04, .929, "C024   /   What changed in 2025?", color=INK, size=26, weight="bold")
    for j, title in enumerate(("Earlier DECam", "2025 exposure", "Difference")):
        fig.text(.290 + j*.282, .855, title, size=16, color=TEAL, ha="center")
    for i, (data, band, date) in enumerate(zip(sets, ("i", "r"), ("30 Sep", "27 Oct"))):
        frames = [f for f in data if f.band == band and not f.name.startswith("ps1")]
        source = [f for f in frames if f.source]
        refs = [f for f in frames if not f.source]
        ids = np.array([0])
        models = [Model(refs, [], ids, subtract=False), Model(source, [], ids, subtract=False),
                  Model(source, refs, ids)]
        fig.text(.026, .662 - i*.36, date, size=16, color=INK, weight="bold")
        fig.text(.026, .627 - i*.36, f"{band} band", size=14, color=TEAL)
        for j, m in enumerate(models):
            ax = fig.add_axes([.155 + j*.282, .488 - i*.36, .270, .345])
            xy = grid(5, 50)
            sample = interpolation(xy) @ m.maps[0].sum(axis=0).ravel()
            values = sample.reshape(101, 101) / np.sqrt(m.norm(np.zeros(2)))
            image = ax.imshow(values[:, ::-1], origin="lower", cmap="magma", vmin=-3, vmax=11,
                              interpolation="nearest", extent=(-5.05, 5.05, -5.05, 5.05))
            for sign in (-1, 1):
                line = np.array([1.45, 2.15])*sign
                ax.plot(line, [0, 0], color="white", lw=1.2)
                ax.plot([0, 0], line, color="white", lw=1.2)
            ax.plot([2.35, 4.35], [-4.3, -4.3], color="white", lw=2)
            ax.text(3.35, -4.0, "2″", size=12, ha="center", color="white")
            ax.set_axis_off()
    fig.text(.038, .054, "North up, east left. Crosshairs mark the forecast.", size=13, color=TEAL)
    cax = fig.add_axes([.63, .068, .35, .016])
    cb = fig.colorbar(image, cax=cax, orientation="horizontal", ticks=[-3, 0, 5, 10])
    cb.ax.tick_params(colors=TEAL, labelsize=10)
    cb.set_label("Fitted noise units", color=TEAL, fontsize=11, labelpad=0)
    cb.outline.set_visible(False)
    fig.savefig(HERE / "fields.png", dpi=160, metadata={"Software": "Grokagora"})
    plt.close(fig)
