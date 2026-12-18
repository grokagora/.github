"""Enumerate all hour exclusions with the observed number removed on each night."""

from itertools import batched, chain, combinations, product

import numpy as np
from clock_io import rows, save


def exclusions(group, omit):
    choices = [list(combinations(np.flatnonzero(g), (g & omit).sum())) for g in group.T]
    for batch in batched(product(*choices), 512):
        dropped = np.array([list(chain.from_iterable(v)) for v in batch])
        keep = np.ones((len(batch), len(group)))
        keep[np.arange(len(batch))[:, None], dropped] = 0
        yield keep


def correlations(y, phase, group, keep):
    counts = keep @ phase
    levels = (keep[:, None, :] * y) @ phase / np.maximum(1, counts[:, None, :])
    centered = (y - levels @ phase.T) * keep[:, None, :]
    means = centered @ group / (keep @ group)[:, None, :]
    means -= means.mean(axis=2, keepdims=True)
    z = means / np.linalg.norm(means, axis=2, keepdims=True)
    return (z[:, :1] * z[:, 1:]).sum(axis=2)


def main():
    matched = rows("thermal_source_hours.csv")
    data = [r for r in rows("ground_hours.csv") if r["arrival"]]
    if [r["center"] for r in data] != [r["center"] for r in matched]:
        raise ValueError("Mismatched geophone hours")
    dates = np.array([r["midnight"] for r in data])
    offsets = np.array([r["hours"] for r in data])
    group = dates[:, None] == np.unique(dates)
    phase = offsets[:, None] == np.unique(offsets)
    y = np.log([[float(r[k]) for r in data] for k in ("hadley", "arrival", "ratio")])
    stats = []
    for scope in ("remove", "expanded"):
        if scope == "remove":
            omit = np.array([any(int(r[k]) for k in ("rock", "module", "other")) for r in matched])
        else:
            omit = np.array([int(r["expanded"]) > 0 for r in matched])
        actual = correlations(y, phase, group, (~omit)[None, :].astype(float))[0]
        result = []
        for keep in exclusions(group, omit):
            fixed = (keep @ phase == ((~omit).astype(int) @ phase)).all(axis=1)
            result.append(np.column_stack([correlations(y, phase, group, keep), fixed]))
        results = np.concatenate(result)
        (source,) = [
            r
            for r in rows("thermal_source_comparison.csv")
            if r["screen"] == scope and r["comparison"] == "nights"
        ]
        for key, r, v in zip(("arrival", "ratio"), actual, results[:, :2].T, strict=True):
            if abs(r - float(source[key])) > 1e-7:
                raise ValueError("Exclusion fit differs")
            for screen, dist in [("night", v), ("night_and_offset", v[results[:, 2] == 1])]:
                stats.append(
                    [
                        scope,
                        screen,
                        key,
                        len(dist),
                        r,
                        *np.quantile(dist, [0.025, 0.5, 0.975]),
                        int((dist <= r + 1e-10).sum()),
                    ]
                )
    save(
        "thermal_source_drop.csv",
        "screen preserve measure choices actual low median high at_or_below",
        stats,
    )


if __name__ == "__main__":
    main()
