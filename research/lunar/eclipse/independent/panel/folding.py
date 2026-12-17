"""Estimate the center of a dip from a quadratic or mirrored pairs of readings."""

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def pooled(curves, grid):
    channels = []
    for t, x in curves:
        n = len(x) // 4
        if not n:
            continue
        baseline = np.median(np.r_[x[:n], x[-n:]])
        if baseline <= 10:
            continue
        y = np.interp(grid, t, x / baseline, left=np.nan, right=np.nan)
        i = np.clip(np.searchsorted(t, grid), 1, len(t) - 1)
        gap = (t[i] - t[i - 1] > 120) & (grid > t[i - 1]) & (grid < t[i])
        y[gap] = np.nan
        channels.append(y)
    if not channels:
        return np.full_like(grid, np.nan, dtype=float)
    count = np.isfinite(channels).sum(axis=0)
    return np.nansum(channels, axis=0) / np.where(2 * count >= len(channels), count, np.nan)


def quadratic(t, y, low):
    i = np.nanargmin(y)
    a = b = i
    while a > 0 and low[a - 1]:
        a -= 1
    while b + 1 < len(low) and low[b + 1]:
        b += 1
    mid = float(t[a] + t[b]) / 2
    if b - a >= 2:
        u, v, _ = np.polyfit(t[a:b + 1] - mid, y[a:b + 1], 2)
        if u > 0:
            vertex = mid - v / (2 * u)
            if t[a] <= vertex <= t[b]:
                return float(vertex)
    return mid


def minimum(centers, loss, allowed):
    values = np.where(allowed, loss, np.inf)
    i = np.argmin(values)
    if i == 0 or i == len(centers) - 1:
        return None
    left, best, right = values[i - 1:i + 2]
    t = float(centers[i])
    if np.isfinite(left) and np.isfinite(right) and min(left, right) > best:
        t += 2.5 * (left - right) / (left + right - 2 * best)
    return float(t)


def estimate(curves, origin):
    """Return quadratic, mirror and relaxed mirror times in seconds from midnight."""
    grid = origin + np.arange(0, 12 * 3600, 30)
    y = pooled(curves, grid)
    valid = np.isfinite(y)
    if not valid.any():
        return None, None, None
    windows = sliding_window_view(np.pad(y, 4, constant_values=np.nan), 9)
    smooth = y.copy()
    smooth[valid] = np.nanmedian(windows[valid], axis=1)
    floor = np.nanmin(smooth)
    low = smooth <= floor + 0.1 * (np.nanpercentile(smooth, 90) - floor)
    base = quadratic(grid, smooth, low)
    coarse = 5 * round(np.median(grid[low]) / 5)

    # The 90-minute search has a further 180 minutes of samples on each side.
    axis = coarse + np.arange(-16200, 16201, 5)
    signal = np.interp(axis, grid, y, left=np.nan, right=np.nan)
    centers = np.arange(2160, 4321)
    lags = np.arange(6, 2161, 6)
    diff = np.abs(signal[centers[:, None] + lags] - signal[centers[:, None] - lags])
    pairs = np.isfinite(diff)
    total = pairs.sum(axis=1)
    loss = np.nansum(diff, axis=1) / np.maximum(total, 1)
    outer = pairs[:, 180:].sum(axis=1)
    relaxed = (total >= 216) & (outer >= 54)
    strict = relaxed & (total - outer >= 54)
    return base, minimum(axis[centers], loss, strict), minimum(axis[centers], loss, relaxed)
