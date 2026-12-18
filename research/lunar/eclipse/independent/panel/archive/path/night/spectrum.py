"""Look for spectral concentration or 32-slot periodicity in 76 S15 nights."""

import argparse
import csv
import hashlib
import io
from datetime import datetime
from pathlib import Path

import numpy as np
from obspy import read

HERE = Path(__file__).resolve().parent
HZ = np.arange(257) * 53 / 512
BAND = (HZ >= 3) & (HZ < 8)
LINE = np.arange(257) % 16 == 0
AWAY = np.abs((np.arange(257) + 8) % 16 - 8) > 2
INTERVALS = [slice(9), slice(9, 42), slice(42, None), slice(None)]


def blocks(path, row, station="S15"):
    if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError(f"{path.name} digest")
    stream = read(str(path), format="MSEED")
    if any(
        t.stats.sampling_rate != 53 or t.stats.channel != "SHZ" or t.stats.station != station
        for t in stream
    ):
        raise ValueError(f"Unexpected channel or rate in {path.name}")
    data = np.concatenate([t.data[: len(t.data) // 530 * 530].reshape(-1, 530) for t in stream])
    valid = data != -1
    adjacent = valid[:, 1:] & valid[:, :-1]
    d = np.where(adjacent, np.diff(data.astype(float), axis=1), 0)
    n = adjacent.sum(1)
    keep = (n >= 390) & (np.max(abs(d), axis=1) > 0)
    raw = np.sqrt((d[keep] ** 2).sum(1) / n[keep])
    if "median_rms" in row and (
        len(raw) != int(row["blocks"]) or round(float(np.median(raw)), 9) != float(row["median_rms"])
    ):
        raise ValueError(f"Original statistic changed in {path.name}")
    count = {"S14": 30, "S15": 28, "S16": 29}[station]
    regular = (
        (valid[:, 32:] == valid[:, :-32]).all(1)
        & (valid[:, :32].sum(1) == count)
        & (adjacent[:, :32].sum(1) == 2 * count - 32)
    )
    return d[keep & regular], adjacent[keep & regular]


def products(z):
    # Padding prevents circular overlap at lags through 256 samples.
    power = (abs(np.fft.rfft(z, n=1024, axis=1)) ** 2).sum(0)
    return np.fft.irfft(power)[:257]


def spectrum(d, mask):
    # Every lag uses only valid pairs. No filled value contributes to the denominator.
    cov = products(d) / products(mask)
    taper = (1 + np.cos(np.arange(257) * np.pi / 256)) / 2
    bins = np.fft.hfft(cov * taper)[:257] / 256
    bins[[0, -1]] /= 2
    if not np.isclose(bins.sum(), cov[0]):
        raise ValueError("Spectral normalization")
    return bins


def night(root, row):
    t = datetime.fromisoformat(row["utc"])
    x = np.cos(2 * np.pi * (t - datetime(1972, 2, 1)).total_seconds() / (86400 * 365.2422))
    d, mask = blocks(root / ".raw" / f"{t:%Y-%j}.mseed", row)
    jump = np.max(abs(d), axis=1)
    # Sixteen repeats, each with 24 observed differences and eight masked positions.
    cycles = d[:, :512].reshape(-1, 16, 32)
    residual = cycles - cycles.mean(axis=1, keepdims=True)
    raw = (cycles**2).sum((1, 2)) / 384
    clean = (residual**2).sum((1, 2)) / 384
    stats = [x, float(row["median_rms"]), len(d), int((jump >= 64).sum())]
    for ok in (jump >= 0, jump <= 8, jump <= 2):
        stats.extend([int(ok.sum()), np.sqrt(np.median(raw[ok])), np.sqrt(np.median(clean[ok]))])
    ok = jump <= 8
    p = spectrum(d[ok], mask[ok])
    stats.extend(
        [p.sum(), p[BAND].sum(), p[AWAY].sum(), HZ[p.argmax()], p[BAND] @ HZ[BAND] / p[BAND].sum()]
    )
    return t, stats, p


def slope(x, y):
    xc = x - x.mean()
    return xc @ y / (xc @ xc)


def report(dates, data, p):
    x = data[:, 0]
    print(
        "subset n reference regular remove32 reject8 both reject2_both broad_power off_harmonics centroid"
    )
    for k in INTERVALS:
        features = [np.log(data[k, j]) for j in [1, 5, 6, 8, 9, 12, 14, 15]] + [data[k, 17]]
        print(dates[k][0].date(), len(x[k]), *[f"{np.corrcoef(x[k], v)[0, 1]:.4f}" for v in features])
        b = slope(x[k], p[k])
        print(
            "percent of total slope in 3-8 Hz, harmonic bins, away from harmonics, largest contiguous five bins",
            *[
                f"{100 * q / b.sum():.1f}"
                for q in (
                    b[BAND].sum(),
                    b[LINE].sum(),
                    b[AWAY].sum(),
                    np.convolve(b, np.ones(5), "valid").max(),
                )
            ],
        )
    print("year, Jan-Mar vs prior Aug-Oct percent change in reference and after both controls")
    for year in range(1972, 1978):
        winter = [d.year == year and d.month <= 3 for d in dates]
        autumn = [d.year == year - 1 and 8 <= d.month <= 10 for d in dates]
        print(
            year,
            *[
                f"{100 * (np.median(data[winter, j]) / np.median(data[autumn, j]) - 1):+.2f}"
                for j in (1, 9)
            ],
        )
    print("peak at 3 and 4 times 53/32 Hz", *[int(np.sum(data[:, 16] == HZ[i])) for i in [48, 64]])


def save(name, header, rows, check):
    text = io.StringIO()
    out = csv.writer(text, lineterminator="\n")
    out.writerow(header.split())
    for key, *values in rows:
        out.writerow([key, *[f"{v:.9f}" if isinstance(v, float) else v for v in values]])
    file = HERE / name
    if check:
        if file.read_bytes() != text.getvalue().encode():
            raise ValueError(f"{name} differs")
    else:
        file.write_bytes(text.getvalue().encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with (args.root / "midnights.csv").open() as fp:
        results = [night(args.root, row) for row in csv.DictReader(fp)]
    dates, stats, p = zip(*results)
    if len(dates) != 76:
        raise ValueError("Expected 76 nights")
    data, p = np.array(stats), np.array(p)
    report(dates, data, p)
    save(
        "spectral_nights.csv",
        "utc feb_cos original regular_blocks jumps_ge64 n512 rms512 remove32 n8 rms8 remove32_8 n2 rms2 remove32_2 total band3_8 away peak_hz centroid3_8_hz",
        ([t.isoformat(), *values] for t, values in zip(dates, stats)),
        args.check,
    )
    spectra = np.column_stack([np.median(p, axis=0), *[slope(data[k, 0], p[k]) for k in INTERVALS]])
    save(
        "frequencies.csv",
        "nominal_hz median_power early_slope development_slope later_slope pooled_slope",
        ([f"{f:.9f}", *values] for f, values in zip(HZ, spectra)),
        args.check,
    )


if __name__ == "__main__":
    main()
