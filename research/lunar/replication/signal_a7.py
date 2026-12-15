"""Align Apollo passive-seismic components to ATT, then compare to an A7 stack."""

from datetime import datetime
from functools import cache

import numpy as np
from obspy import UTCDateTime, read, read_inventory
from scipy import signal

from fetch import CACHE, STATION, TRAINING

RATE = 8
CHANNELS = {s: ("mh1", "mh2", "mhz") for s in ("12", "15", "16")}
CHANNELS["14"] = ("mh1", "mh2")
START = 120
END = 600
LAG = 120
DAY = 86400


def seconds(key):
    return int(key[9:11]) * 3600 + int(key[11:13]) * 60


def paths(day, station, channel):
    return sorted(CACHE.glob(f"xa.s{station}.*.{channel}.{day.replace('-', '.')}.*.mseed"))


def trace(day, station, channel):
    files = paths(day, station, channel)
    if len(files) != 1:
        return None
    traces = read(str(files[0]), format="MSEED")
    if len(traces) != 1:
        return None
    return traces[0]


@cache
def correction(station, channel, mode):
    inv = read_inventory(str(CACHE / STATION))
    freq = np.fft.rfftfreq(1024, 1 / RATE)
    response = inv.get_response(f"XA.S{station}.{mode}.{channel.upper()}", UTCDateTime("1976-01-01"))
    transfer = response.get_evalresp_response_for_frequencies(freq, output="VEL")
    passband = np.interp(freq, [0.25, 0.45, 1.15, 1.5], [0, 1, 1, 0])
    inverse = np.divide(passband, transfer, out=np.zeros_like(transfer), where=passband > 0)
    return np.fft.fftshift(np.fft.irfft(inverse))[352:673] * 1e9


def aligned(day, station):
    stamp = UTCDateTime(datetime.strptime(day, "%Y-%j"))
    att = trace(day, station, "att")
    if att is None:
        return None
    valid = att.data != -1
    seconds_true = att.data[valid] - stamp.timestamp
    nominal = att.times(reftime=stamp)[valid]
    if len(nominal) < 2:
        return None
    grid = np.arange(DAY * RATE) / RATE
    components = []
    bad = np.zeros(len(grid), bool)
    bad[:20 * RATE] = bad[-20 * RATE:] = True
    for channel in CHANNELS[station]:
        tr = trace(day, station, channel)
        if tr is None:
            return None
        values = tr.data.astype(float)
        good = values != -1
        if good.sum() < 2:
            return None
        times = tr.times(reftime=stamp)[good]
        corrected = times + np.interp(times, nominal, seconds_true - nominal)
        if np.any(np.diff(corrected) <= 0):
            return None
        for timeset, step in ((corrected, tr.stats.delta), (seconds_true, att.stats.delta)):
            bad |= (grid < timeset[0]) | (grid > timeset[-1])
            for i in np.flatnonzero(np.diff(timeset) > step + 2):
                bad[max(0, int(timeset[i] * RATE)):int(timeset[i + 1] * RATE) + 1] = True
        if bad.all():
            return None
        x = np.interp(grid, corrected, values[good])
        y = signal.oaconvolve(x - np.median(x), correction(station, channel, tr.stats.location), mode="same")
        limit = 5 * 1.4826 * np.median(np.abs(y[~bad]))
        if limit <= 0:
            return None
        components.append(np.clip(y, -limit, limit))
    return np.array(components), bad


def normalized(data):
    centered = data - np.mean(data, axis=-1, keepdims=True)
    return centered / np.linalg.norm(centered, axis=-1, keepdims=True)


def correlate(ref, x):
    n = len(ref)

    def sums(v):
        cumulative = np.cumsum(np.r_[0, v])
        return cumulative[n:] - cumulative[:-n]

    cross = signal.correlate(x, ref, mode="valid", method="fft")
    power = sums(x * x) - sums(x)**2 / n
    return np.divide(cross, np.sqrt(np.maximum(0, power)), out=np.zeros_like(cross), where=power > 0)


def training_data(key):
    t = seconds(key)
    segment = slice((t + START - LAG) * RATE, (t + END + LAG) * RATE)
    data = {}
    for station in CHANNELS:
        components, bad = aligned(key[:8], station)
        if bad[segment].any():
            raise ValueError(f"Unusable training segment at {key} S{station}")
        data[station] = components[:, segment]
    return data


def templates():
    pad = LAG * RATE
    first = training_data(TRAINING[0])
    reference = {s: normalized(x[:, pad:-pad]) for s, x in first.items()}
    offsets = []
    stack = {s: data.copy() for s, data in reference.items()}
    for key in TRAINING[1:]:
        data = training_data(key)
        curves = []
        for station, ref in reference.items():
            curves.append(np.mean([
                correlate(a, b) for a, b in zip(ref, data[station], strict=True)
            ], axis=0))
        mean = np.mean(curves, axis=0)
        peak = np.argmax(abs(mean))
        sign = int(np.sign(mean[peak]))
        offsets.append((key, f"{(peak - pad) / RATE:.3f}", sign,
                        *(f"{curve[peak]:.6f}" for curve in curves)))
        for s in stack:
            stack[s] += sign * normalized(data[s][:, peak:peak + (END - START) * RATE])
    return {s: normalized(x) for s, x in stack.items()}, offsets


def station_curve(day, station, ref):
    """Daily robust scores indexed by the template anchor, in eighths of a second."""
    out = np.full(DAY * RATE, np.nan)
    record = aligned(day, station)
    if record is None:
        return out
    data, bad = record
    n = ref.shape[1]
    count = np.cumsum(np.r_[0, bad], dtype=int)
    usable = (count[n:] == count[:-n])
    usable[:START * RATE] = False
    if usable.sum() < 600 * RATE:
        return out
    curves = [correlate(a, b) for a, b in zip(ref, data, strict=True)]
    average = np.mean(curves, axis=0)[usable]
    center = np.median(average)
    scale = 1.4826 * np.median(abs(average - center))
    if scale > 0:
        out[np.flatnonzero(usable) - START * RATE] = (average - center) / scale
    return out
