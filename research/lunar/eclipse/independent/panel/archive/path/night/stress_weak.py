"""Measure the frequency mix of weaker events on alternate blocks from those used for ranking."""

from datetime import datetime

import numpy as np
from clock_io import rows, save
from event_mask import timed_blocks
from stress_read import CACHE, GAP, PAD, bands
from stress_shape import DRAWS, seasonal


def split(row):
    a, b = (datetime.fromisoformat(row[k]) for k in ("start", "end"))
    path = CACHE / f"{a:%Y-%j-%H%M}-{b:%H%M}.mseed"
    blocks = timed_blocks(path, row["sha256"], a)
    t, d, m = (np.concatenate(v) for v in zip(*blocks, strict=True))
    result = np.zeros((2, 2))
    for label, start, end, w in [
        ("pre", a - PAD, a - GAP, -0.5),
        ("event", a, b, 1),
        ("post", b + GAP, b + PAD, -0.5),
    ]:
        use = np.flatnonzero((t >= (start - a).total_seconds()) & (t + 10 <= (end - a).total_seconds()))
        if len(use) != int(row[label]) or len(use) < 2:
            raise ValueError(row["start"])
        use = use[np.argsort(t[use])]
        for j in (0, 1):
            index = use[j::2]
            s = bands(d[index], m[index])
            result[j] += w * np.array([s[:10].sum(), s[10:14].sum()])
    return result


def compare(events, target, rng):
    power = np.array([split(r) for r in events])
    n = len(power)
    order = power[:, :, 0].argsort(axis=0).argsort(axis=0)
    rank = (order + 0.5) / n
    dates, ix = np.unique([r["midnight"] for r in events], return_inverse=True)
    k = len(dates)
    w = rng.multinomial(k, np.ones(k) / k, DRAWS)[:, ix]
    weights = np.vstack([np.ones(n), w])
    for name, keep in (
        ("all", rank < 1),
        ("lower", rank < 0.5),
        ("upper", rank >= 0.5),
        ("middle", abs(rank - 0.5) < 0.25),
    ):
        # Keep the same resampled nights when we exchange the ranking and measurement sets.
        samples = []
        for j in (0, 1):
            take = keep[:, j]
            part = weights[:, take]
            samples.append(part @ power[take, 1 - j] / part.sum(axis=1, keepdims=True))
        mid, edge = np.mean(samples, axis=0).T
        residual = edge * target[:, 0] - mid * target[:, 1]
        estimates = np.column_stack([mid, edge, residual])
        for stat, value in zip(
            ("fit", "lo", "hi"),
            [estimates[0], *np.quantile(estimates[1:], [0.025, 0.975], axis=0)],
            strict=True,
        ):
            yield events[0]["type"], name, keep[:, 0].sum(), stat, *value


def main():
    rng = np.random.default_rng(815)
    later = seasonal([r for r in rows("stress_nights.csv") if r["midnight"] >= "1975"], rng)
    target = np.column_stack([later[:, :10].sum(axis=1), later[:, 10:14].sum(axis=1)])
    events = [r for r in rows("stress_events.csv") if r["hz30"]]
    result = []
    for kind in ("5", "1", "2"):
        result.extend(compare([r for r in events if r["type"] == kind], target, rng))
    save("stress_weak.csv", "type group windows summary mid edge excess_product", result)


if __name__ == "__main__":
    main()
