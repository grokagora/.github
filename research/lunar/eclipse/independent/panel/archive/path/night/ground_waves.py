"""Look for a propagating arrival in the Apollo 17 geophones at matched UTC hours."""

import io
from datetime import datetime
from hashlib import sha256

import numpy as np
from clock_io import rows, save
from ground_archive import directory, filenames, targets, waveform
from obspy import read

DT = 0.0085
N = 2400
FREQ = np.fft.rfftfreq(N, DT)
MID = (FREQ >= 3) & (FREQ < 8)
HIGH = (FREQ >= 10) & (FREQ < 26.5)
LAG = DT * (np.arange(N) - N // 2)
WINDOWS = {"arrival": 1.4, "near": 2.4, "far": 3.4}


def segments(raw, name, previous):
    (trace,) = read(io.BytesIO(raw), format="MSEED")
    start = datetime.strptime(name[:8] + name[-5:-3], "%Y%m%d%H")
    skew = (trace.stats.starttime.datetime - start).total_seconds()
    if skew not in (0, 0.5) or abs(trace.stats.delta - DT) > 1e-8:
        raise ValueError(f"Unexpected time grid for {name}")
    offset = round((2.4 + 1800 * previous - skew) / DT)
    x = trace.data[offset : offset + 88 * N].astype(float).reshape(88, N)
    i = np.arange(1, N)
    last = np.maximum.accumulate(np.where(np.diff(x) != 0, i, 0), axis=1)
    run = np.where(np.isfinite(x).all(axis=1), (i - last).max(axis=1) + 1, N)
    return x, run, skew


def paired(names, lookup, hashes):
    traces = []
    for i, name in enumerate(names):
        raw = waveform(lookup[name])
        if sha256(raw).hexdigest() != hashes[name]:
            raise ValueError(name)
        traces.append(segments(raw, name, i < 2))
    if any(traces[i][2] != traces[i + 1][2] for i in (0, 2)):
        raise ValueError("Mismatched geophone grids")
    run = np.maximum(*[np.concatenate([traces[k][1], traces[k + 2][1]]) for k in (0, 1)])
    x = np.stack([np.concatenate([traces[k][0], traces[k + 2][0]]) for k in (0, 1)])
    return x, run


def rms(x):
    return np.sqrt(np.mean(x * x))


def mask(delay):
    return np.abs(np.abs(LAG) - delay) <= 0.25


def correlate(a, b):
    # Positive lag means G3 is later. Each frequency and each segment have equal weight.
    cross = np.zeros(len(FREQ), complex)
    cross[MID] = np.mean(a * b.conj(), axis=0)
    return np.fft.fftshift(np.fft.irfft(cross)) * N / (2 * MID.sum())


def measure(x):
    z = np.fft.rfft((x - x.mean(axis=2, keepdims=True)) * np.hanning(N))
    power = abs(z) ** 2
    ratio = power[:, :, MID].sum(axis=2) / power[:, :, HIGH].sum(axis=2)
    ratios = np.median(ratio, axis=1)
    u = z[:, :, MID]
    a, b = u / np.maximum(abs(u), 1e-100)
    real = correlate(a, b)
    shifted = correlate(a, np.roll(b, 5, axis=0))
    metrics = [
        *ratios,
        np.sqrt(np.prod(ratios)),
        *[rms(real[mask(d)]) for d in WINDOWS.values()],
        rms(shifted[mask(1.4)]),
        real[N // 2],
    ]
    if not np.isfinite(metrics).all():
        raise ValueError("Invalid spectral estimate")
    return real, shifted, metrics


def stacks(records):
    nights = sorted({k for k, _, _ in records})
    result = {}
    for label, group in [("all", nights), ("first", nights[::2]), ("second", nights[1::2])]:
        for shifted in (False, True):
            traces = [s if shifted else r for k, r, s in records if k in group]
            name = label + ("_shift" if shifted else "")
            result[name] = np.mean(traces, axis=0)
    return result


def summarize(profiles):
    for name, x in profiles.items():
        for label, delay in WINDOWS.items():
            zone = mask(delay)
            stats = [name, label, x[N // 2], rms(x[zone])]
            for side in (-1, 1):
                indices = np.flatnonzero(zone & (side * LAG > 0))
                j = indices[np.argmax(abs(x[indices]))]
                stats.extend([rms(x[indices]), LAG[j], x[j]])
            yield stats


def process(limit, lookup, hashes):
    hours, records = [], []
    for r in targets():
        names = list(filenames(r["center"]))
        x = np.empty((2, 0, N))
        if all(hashes[n] for n in names):
            data, run = paired(names, lookup, hashes)
            x = data[:, run * DT < limit]
        count = x.shape[1]
        data = [""] * 8
        if count * N * DT >= 1800:
            real, shifted, data = measure(x)
            records.append((r["midnight"], real, shifted))
        hours.append(
            [r["midnight"], r["hours"], r["center"], count, float(r["mid"]) / float(r["high"]), *data]
        )
    return hours, records


def main():
    lookup = directory()
    hashes = {r["file"]: r["sha256"] for r in rows("ground_archive.csv")}
    hours, records = process(2, lookup, hashes)
    save(
        "ground_hours.csv",
        "midnight hours center segments hadley geo3 geo4 ratio arrival near far shift zero",
        hours,
    )
    profiles = stacks(records)
    save("ground_lags.csv", "seconds " + " ".join(profiles), zip(LAG, *profiles.values()))
    save(
        "ground_stacks.csv",
        "set region zero rms neg_rms neg_lag neg_peak pos_rms pos_lag pos_peak",
        summarize(profiles),
    )
    sensitivity = []
    for limit in (0.5, 1, 2, 4):
        pairs = records if limit == 2 else process(limit, lookup, hashes)[1]
        dates = {k for k, _, _ in pairs}
        means = {
            "raw": np.mean([r for _, r, _ in pairs], axis=0),
            "shift": np.mean([s for _, _, s in pairs], axis=0),
        }
        # A purely instantaneous common signal has an even correlation in the two lag signs.
        for key, x in list(means.items()):
            means[key + "_odd"] = (x - np.roll(x[::-1], 1)) / 2
        for key, x in means.items():
            idx = np.flatnonzero(mask(1.4) & (LAG > 0))
            peak = idx[np.argmax(abs(x[idx]))]
            sensitivity.append(
                [
                    limit,
                    len(pairs),
                    len(dates),
                    key,
                    LAG[peak],
                    x[peak],
                    *[rms(x[mask(d)]) for d in WINDOWS.values()],
                ]
            )
    save("ground_sensitivity.csv", "limit hours nights series lag peak arrival near far", sensitivity)


if __name__ == "__main__":
    main()
