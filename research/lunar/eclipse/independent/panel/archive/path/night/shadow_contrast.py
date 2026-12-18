"""Measure symmetric and separate changes at the two edges of each eclipse."""

from collections import defaultdict
from pathlib import Path

import numpy as np
from clock_io import rows, save

OUT = Path(__file__).resolve().parent
PHASES = ("edges", "ingress", "egress", "peak")
BANDS = ("mid", "high", "ratio")


def compare(group, method):
    suffix = "" if method == "all" else "_" + method
    levels = {}
    for r in group:
        lo, hi = np.log([float(r[k + suffix]) for k in ("mid", "high")])
        levels[r["phase"]] = np.array([lo, hi, lo - hi])
    start = levels["ingress"] - levels["before"]
    end = levels["egress"] - levels["after"]
    result = [(start + end) / 2, start, end]
    if "peak" in levels:
        result.append(levels["peak"] - (levels["before"] + levels["after"]) / 2)
    return np.array(result)


def summary(key, sample):
    a = np.vstack(sample)
    count = len(a)
    for k, name in enumerate(BANDS):
        y = a[:, k]
        omit = 100 * np.expm1((y.sum() - y) / (count - 1))
        yield [*key, name, count, int(sum(y > 0)), 100 * np.expm1(y.mean()), np.min(omit), np.max(omit)]


def main():
    periods = defaultdict(list)
    for r in rows(OUT / "shadow_bands.csv"):
        periods[r["date"], int(r["side"])].append(r)
    valid = {k: group for k, group in periods.items() if all(r["mid"] for r in group)}
    records = []
    pooled = defaultdict(list)
    for (date, side), group in sorted(valid.items()):
        if side:
            continue
        controls = [s for s in (-1, 1) if (date, s) in valid]
        if not controls:
            continue
        event = "complete" if any(r["phase"] == "peak" for r in group) else "partial"
        for method in ("all", "away", "quiet"):
            observed = compare(group, method)
            baseline = np.mean([compare(valid[date, s], method) for s in controls], axis=0)
            for i, phase in enumerate(PHASES[: len(observed)]):
                actual = observed[i]
                change = actual - baseline[i]
                records.append(
                    [date, event, len(controls), method, phase, *actual, *baseline[i], *change]
                )
                for fit, y in (("raw", actual), ("matched", change)):
                    pooled[event, method, phase, fit].append(y)
    cols = " ".join(f"{key}_{band}" for key in ("raw", "baseline", "matched") for band in BANDS)
    save(OUT / "shadow_contrasts.csv", "date eclipse controls screen phase " + cols, records)
    save(
        OUT / "shadow_summary.csv",
        "eclipse screen phase fit band dates positive pct omit_low omit_high",
        (r for k, s in pooled.items() for r in summary(k, s)),
    )


if __name__ == "__main__":
    main()
