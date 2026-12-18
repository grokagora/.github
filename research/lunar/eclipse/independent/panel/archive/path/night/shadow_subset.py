"""Recompute the delay contrast in each spacing group and after dropping each receiver."""

import numpy as np
from clock_io import rows, save


def subsets():
    data = rows("shadow_speed_pairs.csv")
    dates = sorted({r["moon"] for r in data})
    for screen in ("none", "module", "all"):
        for group in ("short", "long", "drop1", "drop2", "drop3", "drop4"):
            measures = []
            for date in dates:
                pairs = [r for r in data if r["moon"] == date and r["screen"] == screen]
                if group in ("short", "long"):
                    chosen = [r for r in pairs if ("3" in r["pair"]) == (group == "short")]
                else:
                    chosen = [r for r in pairs if group[-1] not in r["pair"]]
                if len(chosen) != 3:
                    raise ValueError((screen, group, date))
                pred, swap = np.mean(
                    [[float(r["predicted"]), float(r["swapped"])] for r in chosen], axis=0
                )
                measures.append([date, screen, group, pred, swap, pred - swap])
            for rank, row in enumerate(sorted(measures, key=lambda r: -r[-1]), 1):
                yield *row, rank


if __name__ == "__main__":
    save("shadow_subset.csv", "moon screen group predicted swapped difference rank", subsets())
