# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Compare the timing of the increase in shared waveform power across three sites."""

import argparse
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.ndimage import minimum_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "short"))
from long import decode_lp
from search import training
from sp import LAG, RATE, WIDTH, correlate, gravity, normalized, save
from test_sites import selected

SITES = (17, 15, 16)
FAMILIES = ("A74", "A6", "A7", "A22")
PREDICTION = (142, 164, 191)
WIDTH_ALL = 600 * RATE
TIMING = 360
SHIFTS = 2000


def read(event, station):
    if station == 17:
        rec = gravity.decode(event.tape, int(event.date[5:]))
        anchor = round((event.anchor - rec.start)*RATE)
        valid = minimum_filter1d(rec.valid, 2*LAG+1, mode="constant", cval=False)
        return rec.samples[None, :]*event.sign, valid, anchor
    data, valid, anchor = decode_lp(event, station)
    # Validity covers 480 seconds plus the alignment allowance in decode_lp.
    extra = WIDTH_ALL - WIDTH
    valid = valid[:-extra] & valid[extra:]
    return data[:2], valid, anchor


def rise(products, stop=TIMING):
    series = products[..., :stop]
    t = np.arange(30, stop-29)
    sums = series.cumsum(axis=-1)
    left = sums[..., t-1]
    delta = (sums[..., -1:]-left)/(stop-t) - left/t
    scores = delta * np.sqrt(t*(stop-t)/stop)
    return t[np.argmax(scores, axis=-1)], scores.max(axis=-1)


def within(refs):
    a = normalized(refs)
    i, j = np.tril_indices(len(a), -1)
    products = (a[i]*a[j]).mean(axis=(0, 1)) * a.shape[-1]
    return products.reshape(600, -1).mean(axis=-1)


def build():
    refs = defaultdict(list)
    for family, e in training():
        for station in SITES:
            x, valid, index = read(e, station)
            if 0 <= index < len(valid) and valid[index]:
                refs[family, station].append(x[:, index:index+WIDTH_ALL])
    return {key: np.stack(blocks) for key, blocks in refs.items() if len(blocks) >= 2}


def controls(streams):
    shifts = None
    for data, valid, anchor in streams.values():
        idx = np.arange(anchor % RATE, len(valid), RATE)
        valid_shifts = (idx[valid[idx]] - anchor)//RATE
        shifts = valid_shifts if shifts is None else np.intersect1d(shifts, valid_shifts)
    outside = shifts[abs(shifts) > 2400]
    indices = np.rint(np.linspace(0, len(outside)-1, min(len(outside), SHIFTS))).astype(int)
    return np.r_[0, outside[indices]]


def measure(stream, refs, shifts):
    data, valid, anchor = stream
    if not (0 <= anchor < len(valid) and valid[anchor]):
        return None
    start = TIMING*RATE
    ref = normalized(refs[..., start:]).mean(axis=0)
    # Correlation is linear in the reference after each record is normalized.
    curves = np.mean([correlate(r, x) for r, x in zip(ref, data, strict=True)], axis=0)
    predicted = anchor + shifts*RATE
    scores = curves[predicted[:, None] + start + np.arange(-LAG, LAG+1)]
    lags = np.argmax(scores, axis=1)-LAG
    ref = normalized(refs).mean(axis=0)
    out = []
    for i in range(0, len(shifts), 64):
        indices = (predicted + lags)[i:i+64, None] + np.arange(WIDTH_ALL)
        x = normalized(data[:, indices].transpose(1, 0, 2))
        series = (x*ref).mean(axis=1).reshape(len(x), 600, RATE).mean(axis=2)*WIDTH_ALL
        t, value = rise(series)
        out.append(np.column_stack((t, value, series.mean(axis=1), lags[i:i+64]/RATE)))
    return np.vstack(out)


def evaluate(reference, obs):
    t = obs[:, :, 0]
    timing = (abs(t - reference[:, None]) <= 20).all(axis=0)
    for i, j in combinations(range(len(reference)), 2):
        if reference[i] != reference[j]:
            timing &= (t[i]-t[j]) * (reference[i]-reference[j]) > 0
    full = timing & (obs[:, :, 1:3] > 0).all(axis=(0, 2))
    n = len(timing)-1
    rate = (1 + full[1:].sum())/(1+n)
    return (int(timing[0]), int(full[0]), n, timing[1:].sum(), full[1:].sum(),
            f"{rate:.8f}", int(n >= SHIFTS and full[0] and rate <= .01))


def run():
    refs = build()
    sites, comparisons, sensitivity = [], [], []
    for label, e in selected():
        streams = {s: read(e, s) for s in SITES}
        shifts = controls(streams)
        for family in FAMILIES:
            observations, predicted = [], []
            for j, station in enumerate(SITES):
                examples = refs.get((family, station))
                key = (label, e.tape, family, station)
                if examples is None:
                    sites.append((*key, "", "", "", "", "", "", ""))
                    continue
                auto = rise(within(examples))[0]
                expected = PREDICTION[j] if family == "A74" else auto
                predicted.append(expected)
                obs = measure(streams[station], examples, shifts)
                key += (len(examples), auto, expected)
                if obs is None:
                    sites.append((*key, "", "", "", ""))
                    continue
                t, value, cc, lag = obs[0]
                sites.append((*key, int(t), f"{value:.8f}", f"{cc:.8f}", f"{lag:.4f}"))
                observations.append(obs)
                if label == family:
                    data, _, anchor = streams[station]
                    start = anchor + round(lag*RATE)
                    x = normalized(data[:, start:start+WIDTH_ALL])
                    ref = normalized(examples).mean(axis=0)
                    series = (x*ref).mean(axis=0).reshape(600, RATE).mean(axis=1)*WIDTH_ALL
                    split = series[expected:TIMING].mean() - series[:expected].mean()
                    split *= np.sqrt(expected*(TIMING-expected)/TIMING)
                    sensitivity.append((label, station, f"{split:.8f}", f"{split/value:.8f}",
                                        *(rise(series, n)[0] for n in (300, 360, 480, 600))))
            result = (0, 0, len(shifts)-1, "", "", "", 0)
            if len(observations) == len(SITES):
                result = evaluate(np.array(predicted), np.stack(observations))
            comparisons.append((label, e.tape, family, *result))
    return sites, comparisons, sensitivity


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    sites, comparisons, sensitivity = run()
    columns = ("target", "tape", "family")
    save("five/physical/rises.csv", (*columns, "station", "records", "within_s", "prediction_s",
                                    "rise_s", "gain", "cc", "lag_s"), sites, args.check)
    save("five/physical/controls.csv", (*columns, "timed", "positive_and_timed", "shifts",
                                       "timed_shifts", "full_shifts", "tail", "passes"),
         comparisons, args.check)
    save("five/physical/sensitivity.csv", ("target", "station", "fixed_gain", "fraction_of_max",
                                           "first_300", "first_360", "first_480", "first_600"),
         sensitivity, args.check)
