"""Measure the part of the February contrast visible between disjoint pairs of readings."""

import argparse
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from receivers import HERE, read, save

EPOCH = datetime(1972, 2, 1)
NAMES = ("power", "lag", "lag_ratio", "p10_power", "p10_lag", "p10_lag_ratio")


def products(d, mask):
    cycles = d.reshape(-1, 8, 64)
    w = (cycles - cycles.mean(axis=1, keepdims=True)).reshape(-1, 512)
    observed = mask.astype(np.int32)
    result = [(w * w).sum(axis=1) / observed.sum(axis=1)]
    for k in range(1, 16):
        total = np.einsum("ij,ij->i", w[:, :-k], w[:, k:])
        count = np.einsum("ij,ij->i", observed[:, :-k], observed[:, k:])
        result.append(total / count)
    return np.column_stack(result)


def measure(root, row, rng):
    from spectrum import blocks

    stamp = datetime.fromisoformat(row["utc"])
    d, mask = blocks(root / ".raw" / f"{stamp:%Y-%j}.mseed", row)
    peak = abs(d).max(axis=1)
    keep = peak <= 8
    d, mask = d[keep, :512], mask[keep, :512]
    # Inject at sample level so adjoining differences share the same reading error.
    draw = rng.integers(40, size=(len(d), 513), dtype=np.int16)
    noise = (draw == 0).astype(float) - (draw == 1)
    sim = d + np.diff(noise, axis=1) * mask
    return peak[keep], products(d, mask), products(sim, mask)


def summary(b, weights):
    power, lag = b[:, 0], b[:, 2:] @ weights
    if np.any(power <= 0):
        raise ValueError("Constant first 512 slots")
    return np.quantile(np.column_stack((power, lag, lag / power)), [0.5, 0.1], axis=0).ravel()


def compare(x, data):
    changes = 2 * np.polyfit(x, data, 1)[0]
    r = np.corrcoef(x, data.T)[0, 1:]
    return np.round(changes, 8), np.round(r, 6)


def evaluate(dates, x, sets, pairs, weights, limit, scores, shapes, controls):
    raw = np.array([summary(b, weights) for b, _ in pairs])
    added = np.array([summary(b, weights) for _, b in pairs])
    profiles = np.array([np.median(b, axis=0) for b, _ in pairs])
    noisy = np.array([np.median(b, axis=0) for _, b in pairs])
    for name, take in sets.items():
        sub = raw[take]
        delta, r = compare(x[take], sub)
        effect = np.median((added - raw)[take], axis=0)
        for i, label in enumerate(NAMES):
            scores.append([limit, name, label, len(sub), delta[i], r[i], round(effect[i], 8)])
        delta, r = compare(x[take], profiles[take])
        effect = np.median((noisy - profiles)[take], axis=0)
        for k in range(16):
            w = round(weights[k - 2], 8) if k >= 2 else ""
            shapes.append([limit, name, k, w, delta[k], r[k], round(effect[k], 8)])

    for label, p, q in [
        ("same", raw[:, 0], raw[:, 1]),
        ("first_power", *split_blocks(pairs, weights, 0)),
        ("second_power", *split_blocks(pairs, weights, 1)),
    ]:
        train = sets["before"]
        m, b = np.polyfit(q[train], p[train], 1)
        pred = m * q + b
        for period, take in sets.items():
            vals = np.column_stack([p, pred, p - pred])[take]
            delta, r = compare(x[take], vals)
            mae = np.mean(abs(vals[:, 2]))
            controls.append(
                [
                    limit,
                    label,
                    period,
                    len(vals),
                    round(m, 8),
                    round(b, 8),
                    *delta,
                    r[2],
                    round(mae, 8),
                ]
            )

    for i, stamp in enumerate(dates):
        yield [
            stamp,
            limit,
            len(pairs[i][0]),
            round(x[i], 9),
            *np.round(raw[i], 9),
            *np.round(added[i], 9),
        ]


def split_blocks(pairs, weights, side):
    power = [np.median(b[side::2, 0]) for b, _ in pairs]
    lag = [np.median(b[1 - side :: 2, 2:] @ weights) for b, _ in pairs]
    return np.array(power), np.array(lag)


def calibration(dates, x, sets, pairs, weights, root):
    response = {r["utc"]: float(r["response"]) for r in read(root / "band.csv")}
    pulse = np.array([response.get(t, np.nan) for t in dates])
    amp = np.sqrt([np.median(b[:, 2:] @ weights) for b, _ in pairs])
    for name, use in sets.items():
        keep = use & np.isfinite(pulse)
        vals = np.log(np.column_stack([amp, pulse, amp / pulse])[keep])
        delta, r = compare(x[keep], vals)
        yield [name, len(vals), *np.round(100 * np.expm1(delta), 4), *r]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root))
    rng = np.random.default_rng(20261218)
    rows = read(root / "midnights.csv")
    dates = [r["utc"] for r in rows]
    days = [(datetime.fromisoformat(t) - EPOCH).total_seconds() / 86400 for t in dates]
    x = np.cos(2 * np.pi * np.array(days) / 365.2422)
    train = np.array([t < "1975" for t in dates])
    sets = {"before": train, "later": ~train, "all": np.ones(len(rows), dtype=bool)}
    data = [measure(root, row, rng) for row in rows]
    shape = np.median([np.median(b[:, 2:], axis=0) for ok, (_, b, _) in zip(train, data) if ok], axis=0)
    weights = shape / np.linalg.norm(shape)
    nights, scores, shapes, controls = [], [], [], []
    for limit in (8, 2):
        pairs = [(b[peak <= limit], c[peak <= limit]) for peak, b, c in data]
        nights.extend(evaluate(dates, x, sets, pairs, weights, limit, scores, shapes, controls))
    save(
        "readout.csv",
        ["utc", "limit", "blocks", "feb", *NAMES, *["added_" + n for n in NAMES]],
        nights,
        args.check,
    )
    save(
        "readout_scores.csv",
        ["limit", "period", "measure", "n", "change", "r", "added_change"],
        scores,
        args.check,
    )
    save(
        "readout_lags.csv",
        ["limit", "period", "lag", "weight", "change", "r", "added_change"],
        shapes,
        args.check,
    )
    save(
        "readout_fit.csv",
        [
            "limit",
            "split",
            "period",
            "n",
            "slope",
            "intercept",
            "power_change",
            "fitted_change",
            "residual_change",
            "residual_r",
            "mean_abs_error",
        ],
        controls,
        args.check,
    )
    save(
        "readout_band.csv",
        ["period", "n", "lag_amp_pct", "pulse_pct", "ratio_pct", "lag_amp_r", "pulse_r", "ratio_r"],
        calibration(dates, x, sets, [(b, c) for _, b, c in data], weights, root),
        args.check,
    )


if __name__ == "__main__":
    main()
