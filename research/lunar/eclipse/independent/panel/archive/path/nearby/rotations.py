# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Stress-test the matched excess against speech timing and control-window placement."""

import argparse

import numpy as np
from match import read, sample, table, utc

START, END, STOP = utc("0936"), utc("1757"), utc("3642")


def ratios(target, controls):
    fold = controls[None, :, 1:] / target[:, None, 1:]
    use = ((fold >= 0.8) & (fold <= 1.25)).all(axis=2)
    return np.array(
        [
            a[0] / np.median(controls[mask, 0]) if mask.any() else np.nan
            for a, mask in zip(target, use, strict=True)
        ]
    )


def summary(r):
    matched = r[np.isfinite(r)]
    return [
        len(r),
        len(matched),
        int((matched > 1).sum()),
        round(np.median(matched), 5) if len(matched) else "",
    ]


def spaced(times):
    selected = []
    for t in np.sort(times):
        if not selected or t - selected[-1] >= 10:
            selected.append(t)
    return selected


def replay(check):
    calls = read("voice.csv")
    times = np.array([utc(r["get"][4:].replace(":", "")) for r in calls])
    count = np.array([r["counting"] == "1" for r in calls])
    values = sample(np.arange(START, STOP - 9), STOP)
    if not np.all(np.isfinite(values)):
        raise ValueError("Check coverage on shifted grid")
    after = values[END + 10 - START :: 10]
    fixed = ratios(values[: END - START], after)
    rotation, checks = [], []
    for shift in range(END - START):
        slots = (times - START + shift) % (END - START)
        hits = slots[count]
        others = slots[(abs(slots[:, None] - hits) >= 10).all(axis=1)]
        within = ratios(values[hits], values[others])
        rotation.append([shift, *summary(fixed[hits]), *summary(within)])
        if shift:
            continue
        tests = {
            "ordinary_vs_after": fixed[others],
            "spaced_vs_after": fixed[spaced(hits)],
            "spaced_vs_speech": ratios(values[spaced(hits)], values[spaced(others)]),
            "no_open_or_release_vs_after": fixed[hits[2:-1]],
            "no_open_or_release_vs_speech": within[2:-1],
        }
        checks.extend([name, *summary(r)] for name, r in tests.items())
        for s in range(10):
            controls = values[END + 10 - START + s :: 10]
            checks.append([f"grid_{s}", *summary(ratios(values[hits], controls))])
    table(
        rotation,
        "rotations.csv",
        "shift after n_after wins_after ratio_after speech n_speech wins_speech ratio_speech",
        check,
    )
    table(checks, "spacing.csv", "case windows matched higher ratio", check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
