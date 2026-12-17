"""Remove every subset of eclipse pairs and still request five matches."""

import argparse
from itertools import combinations

from transit import geometry, save
from verify_shortlist import GROUPS, extend, rank, sweep


def trials():
    clips = {"14": {}, "16": {}}
    for _, filename, size in GROUPS:
        extend(clips, filename, size)
    order = {site: rank(data) for site, data in clips.items()}
    targets = {day for day, site in geometry() if site == "16"}
    for size in range(len(targets) + 1):
        for kept in combinations(sorted(targets), size):
            removed = targets.difference(kept)
            selected = {}
            for site, labels in order.items():
                top = [v for v in labels if v not in removed][:10]
                selected[site] = {v: clips[site][v][1] for v in top}
            lag, mean, _, hits, pairs = max(sweep(selected, targets), key=lambda r: r[1])
            yield size, " ".join(kept), lag, f"{mean:.8f}", hits, pairs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("dropouts.csv", ["count", "kept", "lag", "mean", "hits", "pairs"], trials(), args.check)
