"""Audit intermediate times and the original threshold by lunar night."""

import numpy as np
from clock_io import HERE, rows, save, utc


def main():
    dense = rows("quiet.csv")
    wide = rows(HERE / "drop_native.csv")
    scores = []
    for metric in ("p10", "p50", "p90"):
        for kind in ("all", "clean"):
            values = {
                (r["utc"], int(r["offset"])): float(r[metric])
                for r in wide
                if r["kind"] == kind and r[metric]
            }
            values.update(
                {
                    (r["utc"], int(r["offset_d"])): float(r[metric])
                    for r in dense
                    if r["minutes"] == "360" and r["screen"] == kind and r[metric]
                }
            )
            for offsets in [(-5, 5), (-5, 0, 5), (-5, -2, 0, 2, 5)]:
                z = np.array(
                    [
                        [values[t, x] for x in offsets]
                        for t in utc
                        if all((t, x) in values for x in offsets)
                    ]
                )
                scores.append(
                    [
                        metric,
                        kind,
                        len(offsets),
                        len(z),
                        np.sum(np.all(np.diff(z, axis=1) < 0, axis=1)),
                        np.min(z[:, 0]),
                        np.max(z[:, -1]),
                        np.mean(z[:, 0, None] > z[:, -1]),
                        np.median(z[:, -1] / z[:, 0]),
                    ]
                )
    save(
        "clock_merge.csv",
        "metric kind times n strictly_descending min_early max_late early_above_late ratio_median",
        scores,
    )


if __name__ == "__main__":
    main()
