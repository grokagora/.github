"""Compare solar cells at matched fractions of AX6 daylight."""

from itertools import product

import numpy as np

LEVELS = np.arange(2, 9) / 10
SHIFTS = np.arange(-240, 241)
ZERO = int(np.flatnonzero(SHIFTS == 0)[0])


def scale(y, split=False):
    n = len(y) // 4
    first, last = y[:n], y[-n:]
    if split:
        return np.array([np.median(first), np.median(last)])
    return np.repeat(np.median(np.r_[first, last]), 2)


def anchors(trace, split=False):
    t, x = trace
    thresholds = scale(x, split)[:, None] * LEVELS
    times = np.full_like(thresholds, np.nan)
    for branch in range(2):
        u, z = (t, x) if branch == 0 else (t[::-1], x[::-1])
        for i, level in enumerate(thresholds[branch]):
            # Ignore isolated low counts such as the late 97, 48, 97 on 1973-12-10.
            below = np.lib.stride_tricks.sliding_window_view(z <= level, 3)
            hits = np.flatnonzero(below.all(axis=1))
            if not len(hits):
                continue
            j = hits[0]
            if j < 1 or abs(u[j] - u[j-1]) > 120:
                continue
            f = (level - z[j-1]) / (z[j] - z[j-1])
            times[branch, i] = u[j-1] + f * (u[j] - u[j-1])
    times[:, times[1] - times[0] < 600] = np.nan
    return times


def heights(times, trace, split=False):
    t, y = trace
    lookup = times[:, :, None] + SHIFTS
    j = np.clip(np.searchsorted(t, lookup), 1, len(t)-1)
    valid = (t[j] - t[j-1] <= 120) & (lookup >= t[0]) & (lookup <= t[-1])
    values = np.where(valid, np.interp(lookup, t, y), np.nan)
    normalized = values / scale(y, split)[:, None, None]
    return (normalized[0] - normalized[1]) * 100


def witness(reference, test, tolerance=0.5):
    """Count distinct ingress samples contradicting a static increasing response.

    Between two reference samples at most 60 s apart, assume the true
    reference stays between their count bounds. Require both the reference
    ordering and the reversed test ordering to survive the stated tolerance.
    """
    t, x = reference
    u, y = test
    j = np.searchsorted(t, u).clip(1, len(x)-1)
    low = np.minimum(x[j], x[j-1])
    high = np.maximum(x[j], x[j-1])
    noon = (t[0] + t[-1]) / 2
    day = scale(x)[0]
    good = (t[j] - t[j-1] < 60) & (u >= t[0]) & (u <= t[-1])
    good &= (low >= 0.2 * day) & (high <= 0.8 * day) & (high - low <= 5)
    good &= np.maximum(abs(y - np.roll(y, 1)), abs(y - np.roll(y, -1))) <= 5
    down = np.flatnonzero(good & (u < noon) & (x[j] <= x[j-1]))
    up = np.flatnonzero(good & (u > noon) & (x[j] >= x[j-1]))
    mask = high[down, None] + 2 * tolerance < low[up]
    mask &= y[down, None] > y[up] + 2 * tolerance
    return int(mask.any(axis=1).sum())


def loss(h):
    # Keep the levels fixed throughout the shift sweep.
    usable = h[np.isfinite(h).all(axis=1)]
    if not len(usable):
        return None
    return np.mean(usable**2, axis=0)


def phase_test(reference, test):
    shifts = []
    for a, b in product((0, 1), repeat=2):
        times = anchors(reference[:, a::2])
        h = heights(times, test[:, b::2])
        if np.isfinite(h).all(axis=1).sum() >= 4:
            shifts.append(SHIFTS[loss(h).argmin()])
    return shifts


def report(key, channel, reference, test):
    times = anchors(reference)
    deep = np.isfinite(times[:, 0]).all()
    h = heights(times, test)
    n = np.isfinite(h).all(axis=1).sum()
    errs = loss(h)
    shift = SHIFTS[errs.argmin()] if n >= 4 else ''
    phases = phase_test(reference, test) if deep else []
    values = [round(x, 3) if np.isfinite(x) else '' for x in h[:, ZERO]]
    counts = [witness(reference, test, a) for a in (0.5, 1.0)]
    row = [*key, channel, int(deep), *values, n, shift, *counts, len(phases),
           min(phases, default=''), max(phases, default='')]
    return row, errs if n >= 4 else None
