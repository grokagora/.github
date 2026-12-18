"""Estimate the direct electrical noise of the Apollo 15 short-period coil and shunt."""

import argparse
import csv
import io
from itertools import pairwise
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FS = 53.0
TEMPERATURE = 320.0
RESISTANCE = 1 / (1 / 1800 + 1 / 2680)
COUNTS_PER_VOLT = 23700 * 204.8
PSD = 4 * 1.380649e-23 * TEMPERATURE * RESISTANCE * COUNTS_PER_VOLT**2
EDGES = np.arange(3, 8.5, 0.5)


def bands(density):
    # One-sided power per Hz to covariance, then the same lag window as spectrum.py.
    cov = np.fft.irfft(density * (FS / 2))[:257]
    taper = (1 + np.cos(np.pi * np.arange(257) / 256)) / 2
    power = np.fft.hfft(cov * taper)[:257] / 256
    power[[0, -1]] /= 2
    if not np.isclose(power.sum(), cov[0], atol=1e-14, rtol=1e-11):
        raise ValueError("Spectral normalization changed")
    edges = np.searchsorted(np.arange(257) * FS / 512, EDGES)
    return np.array([power[a:b].sum() for a, b in pairwise(edges)])


def model(size, folds):
    f = np.fft.rfftfreq(size, 1 / FS)
    difference = 4 * np.sin(np.pi * f / FS) ** 2
    voltage = np.zeros_like(f)
    acceleration = np.zeros_like(f)
    for k in range(-folds, folds + 1):
        w = 2 * np.pi * (f + k * FS)
        # Squared magnitudes of Nunn et al. (2020), equations 2, 4 and 18.
        response = w**2 / (w**2 + 0.31416**2) / (1 + (w / 57.1199) ** 8) ** 2
        w0 = 2 * np.pi
        mechanical = w**2 / ((w0**2 - w**2) ** 2 + (2 * 0.85 * w0 * w) ** 2)
        voltage += response
        acceleration += response * mechanical
    return bands(PSD * difference * voltage), bands(difference * acceleration)


def fit(y, shape):
    scale = max(0, y @ shape / (shape @ shape))
    residual = y - scale * shape
    return 1 - residual @ residual / (y @ y)


def results():
    with (HERE / "season_shape.csv").open() as fp:
        rows = [r for r in csv.DictReader(fp) if r["station"] == "S15" and r["offset_d"] == "0"]
    if len({r["midnight"] for r in rows}) != 76:
        raise ValueError("Expected 76 distinct lunar midnights")
    early = np.array([r["midnight"] < "1975" for r in rows])
    if len(rows) != 76 or early.sum() != 42:
        raise ValueError("Expected 42 earlier and 34 later nights")
    x = np.array([float(r["feb"]) for r in rows])
    y = np.array([[float(r[f"hz{i}"]) for i in range(30, 80, 5)] for r in rows])
    voltage, acceleration = model(32768, 2)
    finer = model(65536, 4)
    if not np.allclose((voltage, acceleration), finer, rtol=1e-8, atol=1e-15):
        raise ValueError("Check integration grid and alias truncation")
    total = voltage.sum()
    base = model(32768, 0)[0].sum()
    template = y[early].mean(axis=0)
    for period, use in (("before", early), ("later", ~early), ("all", np.ones(len(x), bool))):
        delta = 2 * np.polyfit(x[use], y[use], 1)[0]
        yield [
            period,
            int(use.sum()),
            delta.sum(),
            total,
            total * 20 / TEMPERATURE,
            delta.sum() / total,
            round((total - base) / total, 13),
            fit(delta, voltage),
            fit(delta, acceleration),
            fit(delta, template),
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        [
            "period",
            "nights",
            "observed_counts2",
            "resistor_320k_counts2",
            "change_20k_counts2",
            "observed_over_resistor",
            "alias_fraction",
            "voltage_fit",
            "acceleration_fit",
            "baseline_fit",
        ]
    )
    for period, nights, *values in results():
        writer.writerow([period, nights, *(f"{v:.9g}" for v in values)])
    path = HERE / "resistor.csv"
    if args.check:
        if path.read_text() != out.getvalue():
            raise ValueError("resistor.csv changed")
    else:
        path.write_text(out.getvalue())


if __name__ == "__main__":
    main()
