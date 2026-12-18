"""Measure the same ten-day change at three sites around their own midnights."""

from pathlib import Path

import numpy as np
from clock_io import day, night, rows, save


def main():
    records, events = night.load(Path("../../../../../"))
    clocks = [
        r
        for r in rows("local_clock.csv")
        if r["hours"] == "24" and r["clock"] == "local" and r["offset_d"] == "0"
    ]
    cases = []
    scores = []
    for site in (14, 15, 16):
        time, value = np.array(records[site]).T
        clear = np.min(abs(np.floor(time[:, None]) - events), axis=1) > 1
        time = time[clear] + 1 / 96
        value = value[clear] * np.log(10)
        for clock in ("local", "utc"):
            for offset in (3, 5):
                group = []
                for r in clocks:
                    if r["station"] != f"S{site}":
                        continue
                    anchor = day(r["utc"]) + (int(r["shift_h"]) / 24 if clock == "local" else 0)
                    before, after = [value[abs(time - anchor - d) < 0.5] for d in (-offset, offset)]
                    if min(len(before), len(after)) < 24:
                        continue
                    a, b = np.median(before), np.median(after)
                    group.append(
                        [
                            r["station"],
                            clock,
                            offset,
                            r["utc"],
                            len(before),
                            len(after),
                            a,
                            b,
                            np.exp(b - a),
                        ]
                    )
                cases.extend(group)
    for clock in ("local", "utc"):
        for offset in (3, 5):
            all_sites = [r for r in cases if r[1] == clock and r[2] == offset]
            common = set.intersection(
                *[{r[3] for r in all_sites if r[0] == f"S{s}"} for s in (14, 15, 16)]
            )
            for site in (14, 15, 16):
                for label in ("all", "matched"):
                    ratios = np.array(
                        [
                            r[-1]
                            for r in all_sites
                            if r[0] == f"S{site}" and (label == "all" or r[3] in common)
                        ]
                    )
                    scores.append(
                        [
                            f"S{site}",
                            clock,
                            offset,
                            label,
                            len(ratios),
                            int((ratios < 1).sum()),
                            *np.quantile(ratios, [0, 0.1, 0.5, 0.9, 1]),
                        ]
                    )
    save("cross.csv", "site clock offset utc before_blocks after_blocks early late ratio", cases)
    save("cross_scores.csv", "site clock offset dates n lower min p10 p50 p90 max", scores)


if __name__ == "__main__":
    main()
