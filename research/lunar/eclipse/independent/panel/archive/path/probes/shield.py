# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Estimate a sunshield response from Apollo 15 eclipses and compare the two crew visits."""

import argparse
import csv
import io
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ZERO = datetime(1971, 1, 1)
CHANNELS = {26: "AX5", 27: "AT1", 30: "AX2", 41: "AX6", 84: "AX4"}
DAYLIGHT = np.array([48.0, 33.0, 44.0])


def seconds(value):
    return (datetime.fromisoformat(value.rstrip("Z")) - ZERO).total_seconds()


def stamp(t):
    return (ZERO + timedelta(seconds=float(t))).isoformat(timespec="milliseconds") + "Z"


def rows(path):
    with path.open() as file:
        yield from csv.DictReader(file)


def load(archive, cache):
    sys.path.insert(0, str(archive.parents[1]))
    import shield_raw as raw

    sources = {}
    for manifest in (archive / "stations.csv", archive / "path" / "fresh.csv"):
        for row in rows(manifest):
            if row["site"] == "15":
                sources[Path(row["file"]).name] = row
    if len(sources) != 38:
        raise ValueError("Check the two Apollo 15 tape manifests")
    if cache:
        raw.CACHE = cache

    samples = defaultdict(list)
    for row in sources.values():
        tape = raw.fetch(row)
        with tape.open("rb") as file:
            year = raw.HEADER.unpack(file.read(16))[4]
        frames = raw.decode(
            tape, 15, year, datetime(year, 1, 1), datetime(year + 1, 1, 1), CHANNELS, Counter()
        )
        for t, _, channel, value in frames:
            samples[channel].append(((t - ZERO).total_seconds(), value))
    return {key: np.array(sorted(set(series))).T for key, series in samples.items()}


def events(geometry):
    light = defaultdict(list)
    for row in rows(geometry / "curves.csv"):
        if row["station"] == "S15":
            light[row["date"]].append((seconds(row["utc"]), 1 - float(row["fraction"])))
    for row in rows(geometry / "contacts.csv"):
        date = row["date"]
        if row["station"] != "S15" or not row["first_utc"] or row["deployed"] != "1":
            continue
        if date >= "1976":
            continue
        times = tuple(seconds(row[key + "_utc"]) for key in ("first", "peak", "last"))
        yield date, times, np.array(light[date]).T


def response(samples, limits, curve, lag=6, band=15):
    """Fit a local heat balance in counts per second. Consecutive windows overlap."""
    times, counts = samples["AT1"]
    first, _, last = limits
    observed = (first <= times) & (times < last + 7200)
    t, y = times[observed], counts[observed]
    f = np.interp(t, *curve, left=1, right=1)
    elapsed = t[lag:] - t[:-lag]
    kernel = np.ones(lag + 1) / (lag + 1)
    x = np.convolve(y, kernel, "valid") - 171
    visible = np.convolve(f, kernel, "valid")
    use = (abs(elapsed - 54.337 * lag) < 1) & (abs(x) <= band + 1e-8)
    if sum(use) < 10 or min(visible[use]) > 0.5 or max(visible[use]) < 0.8:
        return None
    rate = (y[lag:] - y[:-lag])[use] / elapsed[use]
    design = np.column_stack((np.ones(sum(use)), x[use], visible[use]))
    intercept, decay, gain = np.linalg.lstsq(design, rate, rcond=None)[0]
    if decay >= 0 or gain <= 0:
        raise ValueError("Unphysical heat balance")
    tau = -1 / decay
    rms = np.sqrt(np.mean((rate - intercept - decay * x[use] - gain * visible[use]) ** 2))
    recovery = -3 * np.expm1(-54.337 / tau)
    return [int(sum(use)), round(tau, 2), round(gain, 6), round(rms, 6), round(recovery, 4)]


def matched(samples, limits, band=7):
    """Contrast slow eclipse slopes at approximately the same AT1 reading."""
    t, y = samples["AT1"]
    first, peak, last = limits
    branch = []
    for lo, hi in [(first, peak), (peak, last + 7200)]:
        use = (t >= lo) & (t < hi) & (abs(y - 171) <= band)
        if sum(use) < 5 or max(np.diff(t[use])) > 120:
            return []
        dt = t[use] - t[use].mean()
        slope = np.sum(dt * y[use]) / np.sum(dt**2)
        light = []
        for ch in ("AX4", "AX5", "AX6"):
            u, v = samples[ch]
            j = np.searchsorted(u, t[use])
            if j[0] == 0 or j[-1] == len(u) or max(u[j] - u[j - 1]) > 56:
                return []
            light.append(np.mean(np.interp(t[use], u, v)))
        branch.append((slope, np.array(light)))
    (down, dim), (up, bright) = branch
    if down >= 0 or up <= 0 or np.any(bright <= dim):
        return []
    rates = (up - down) * DAYLIGHT / (bright - dim)
    return [*np.round([down, up], 6), *np.round(dim, 3), *np.round(bright, 3), *np.round(rates, 6)]


def changes(samples, eclipse_windows):
    t, x = samples["AT1"]
    regular = (np.diff(t) >= 53) & (np.diff(t) <= 56)
    outside = regular.copy()
    eclipse = np.zeros_like(regular)
    for _, (first, _, last), _ in eclipse_windows:
        outside &= (t[1:] < first - 3600) | (t[1:] > last + 7200)
        eclipse |= (t[:-1] >= first) & (t[1:] < last + 7200)
    dx = np.diff(x)
    for name, mask in (("eclipse", regular & eclipse), ("outside", outside)):
        yield [
            name,
            int(sum(mask)),
            int(sum(mask & (dx <= -2))),
            int(sum(mask & (dx <= -3))),
            int(min(dx[mask])),
        ]


def outliers(samples, eclipse_windows):
    t, x = samples["AT1"]
    use = (np.diff(t) >= 53) & (np.diff(t) <= 56) & (np.diff(x) <= -2)
    for _, (first, _, last), _ in eclipse_windows:
        use &= (t[1:] < first - 3600) | (t[1:] > last + 7200)
    for i in np.flatnonzero(use):
        u, y = samples["AX2"]
        j = np.searchsorted(u, t[i + 1])
        dy = ""
        if 0 < j < len(u) and 1.80 < u[j] - t[i + 1] < 1.83 and 53 <= u[j] - u[j - 1] <= 56:
            dy = int(y[j] - y[j - 1])
        yield [stamp(t[i + 1]), int(x[i]), int(x[i + 1]), dy]


def save(name, header, data, check):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(data)
    path = HERE / name
    if check:
        if path.read_bytes() != output.getvalue().encode():
            raise ValueError(f"{name} differs")
    else:
        path.write_text(output.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    archive = args.archive.resolve()
    data = load(archive, args.cache)
    windows = list(events(archive.parents[2] / "geometry"))
    table, rates = [], []
    for date, limits, curve in windows:
        fit = response(data, limits, curve)
        table.append([date, *(fit or [""] * 5)])
        comparison = matched(data, limits)
        rates.append([date, *(comparison or [""] * 11)])
    save("shield.csv", "date windows tau_s unit_gain_per_s rms_rate recovery_54s", table, args.check)
    save(
        "slopes.csv",
        "date down_per_s up_per_s dim4 dim5 dim6 bright4 bright5 bright6 rate4 rate5 rate6",
        rates,
        args.check,
    )
    save("steps.csv", "context pairs down_ge2 down_ge3 minimum", changes(data, windows), args.check)
    save("outside.csv", "utc AT1_before AT1_after AX2_change", outliers(data, windows), args.check)


if __name__ == "__main__":
    main()
