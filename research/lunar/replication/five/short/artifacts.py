# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Probe the sensitivity of the A74 short-period matches to sensor artifacts."""

import argparse

import numpy as np
from scipy import signal

from long import SITES, lp_samples
from search import stamp
from sp import OMIT, PACKAGES, RATE, WIDTH, ROOT, decode, events, gravity, normalized, rows, save
from reserved import selected

HEADER = ("date", "station", "lag_s", "original", "frame_removed", "higher_band",
          "lp_residual", "off_site_max_abs", "first_half", "second_half", "lp_r_squared")
TELEMETRY = ("date", "station", "frames", "max_step_s", "synthetic", "blocks", "copies", "lp_rails")
SAMPLES = WIDTH // 2


def targets():
    yield from (e for e in events() if e.kind == "candidate")
    yield from (e for _, e in selected() if e.kind == "outside")


def frame_cut(x):
    harmonics = np.fft.rfftfreq(len(x), 1/RATE) / (53/32)
    spectrum = np.fft.rfft(x)
    spectrum[abs(harmonics-np.rint(harmonics)) < .1/(53/32)] = 0
    return np.fft.irfft(spectrum, n=len(x))


def residual(e, station, x, lag):
    times = e.anchor + 120 + lag + np.arange(-500, WIDTH+500)/RATE
    columns = []
    filt = signal.butter(4, (1.4, 2.4), btype="bandpass", fs=RATE, output="sos")
    for t, v in lp_samples(e, station):
        trace = signal.sosfiltfilt(filt, np.interp(times, t, v))
        columns.extend(trace[500+j:500+j+WIDTH] for j in range(-4, 5))
    matrix = np.column_stack(columns)
    matrix -= matrix.mean(axis=0)
    coeff = np.linalg.lstsq(matrix, x, rcond=None)[0]
    part = matrix @ coeff
    return normalized(x-part), float(part @ part)


def variants(e, station, lag=0):
    data, _, i = decode(e, station)
    i += round(lag*RATE)
    x = normalized(data[i:i+WIDTH])
    high, _, j = decode(e, station, band=(2.45, 3.1))
    j += round(lag*RATE)
    residual_trace, r2 = residual(e, station, x, lag)
    return normalized(np.array([x, frame_cut(x), high[j:j+WIDTH], residual_trace])), r2


def day(e):
    return stamp(e.date, e.anchor).strftime("%Y-%j")


def results():
    training = [e for e in events() if e.kind == "training"]
    stacks = {s: normalized(sum(variants(e, s)[0] for e in training)) for s in PACKAGES}
    lags = {(row["date"], int(row["station"])): float(row["lag_s"]) for row in rows(ROOT / "short/matches.csv")
            if row["kind"] == "candidate"}
    for e in targets():
        for station, stack in stacks.items():
            lag = lags.get((e.date, station), 0.0)
            q, r2 = variants(e, station, lag)
            scores = (stack*q).sum(axis=1)
            off = max(abs(other[0] @ q[0]) for s, other in stacks.items() if s != station)
            half = (normalized(stack[0].reshape(2, SAMPLES))*normalized(q[0].reshape(2, SAMPLES))).sum(axis=1)
            yield (day(e), station, lag, *(f"{v:.8f}" for v in (*scores, off, *half, r2)))


def raw_frames(e, station):
    package = 5 if station == 17 else SITES[station]
    t, frames = gravity.frames(e.tape, int(e.date[5:]), package)
    groups = range(4, 65, 2) if station == 17 else [9, 11, 13, 25, 27, 29, 41, 43, 45, 57, 59, 61]
    if station in PACKAGES:
        groups = [*groups, *(i for i in range(2, 65, 2) if i not in OMIT[station])]
    x = gravity.measurements(frames, groups).astype(">u2")
    return t, frames[:, 0] >> 31, x


def telemetry():
    trained = [e for e in events() if e.kind == "training"]
    for station in (*SITES, 17):
        archives = [raw_frames(e, station)[2].tobytes() for e in trained]
        for e in targets():
            t, synthetic, words = raw_frames(e, station)
            a, b = np.searchsorted(t, (e.anchor, e.anchor+(600 if station == 17 else 1140)))
            earlier = [words[:a].tobytes(), words[b:].tobytes(), *archives]
            chunks = [words[i:i+32].tobytes() for i in range(a, b-31, 32)]
            copies = sum(any(block in archive for archive in earlier) for block in chunks)
            lp = words[a:b, :12] if station != 17 else words[a:b]
            yield (day(e), station, b-a, f"{np.diff(t[a:b]).max():.3f}", synthetic[a:b].sum(),
                   len(chunks), copies, ((lp == 0) | (lp == 1023)).sum())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("five/short/artifacts.csv", HEADER, results(), args.check)
    save("five/short/telemetry.csv", TELEMETRY, telemetry(), args.check)
