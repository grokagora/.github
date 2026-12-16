"""Keep every selected row and top up in original score order."""

import argparse

from scan_gap import HERE, PEAK, save
from train import rows


def challenges():
    selected = rows(HERE/"selected.csv")
    chosen = {(r["day"],r["anchor_s"]) for r in selected}
    for record in selected:
        yield (1, *record.values())
    for record in rows(HERE/"peaks.csv"):
        key = record["day"], record["anchor_s"]
        if len(chosen) >= 192:
            break
        if key not in chosen:
            yield (0, *record.values())
            chosen.add(key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("challenge", ("primary", *PEAK), list(challenges()), args.check)
