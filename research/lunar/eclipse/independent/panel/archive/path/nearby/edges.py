# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Enumerate every possible frame membership for the later control windows."""

import argparse
import sys
from itertools import combinations, pairwise, product

import numpy as np
from free import INTERVALS
from match import changes, compatible
from motion import HERE, stamp, table
from pause import scan
from pulls_check import series
from shape import read
from voice import utc


def distinct(t, start, stop, width):
    # A left-closed interval changes immediately after either edge passes a frame.
    ms = np.rint(t * 1000).astype(np.int64)
    changes = np.unique(np.concatenate([ms, ms - width * 1000])) + 1
    return np.r_[start, changes[(changes > start * 1000) & (changes <= (stop - width) * 1000)] / 1000]


def disjoint(times, width, end):
    # The number of calls is small enough to keep all maximum-size subsets.
    eligible = np.flatnonzero(times + width <= end)
    for n in range(len(eligible), 0, -1):
        choices = [
            list(c)
            for c in combinations(eligible, n)
            if all(times[b] - times[a] >= width for a, b in pairwise(c))
        ]
        if choices:
            return choices
    raise ValueError("No complete windows before recovery")


def verify_grid(t, y, width, starts, peak):
    # Independently check all millisecond starts against the shorter list of edge crossings.
    ms = np.rint(t * 1000).astype(np.int64)
    grid = np.arange(utc("1757") * 1000, (utc("3642") - width) * 1000 + 1)
    left = ms.searchsorted(grid)
    right = ms.searchsorted(grid + width * 1000)
    changed = np.r_[0, np.flatnonzero((np.diff(left) != 0) | (np.diff(right) != 0)) + 1]
    if not np.array_equal(grid[changed], np.rint(starts * 1000)):
        raise ValueError("Window boundaries differ from the millisecond scan")
    strongest = max(np.median(y[left[i] : right[i]]) for i in changed)
    if strongest != peak:
        raise ValueError("Window maximum differs from the millisecond scan")


def other_speech(t, y, times, calls, trim, width, level):
    values = scan(t, y, times, width, 0.8)[0]
    for sec, value in zip(times, values, strict=True):
        distance = abs(sec - calls).min()
        role = "count" if not distance else "overlap" if distance < width else "clear"
        yield [trim, width, stamp(sec), role, round(value, 5), int(value > level)]


def between(t, y, calls, trim, width, level):
    end = utc("1757")
    for start in (utc("0707"), utc("0936")):
        edges = distinct(t, start, end, width)
        # Overlap can change even when no new frame enters the window.
        cut = np.r_[calls - width + 0.001, calls + width]
        edges = np.union1d(edges, cut[(cut >= start) & (cut <= end - width)])
        clear = edges[(abs(edges[:, None] - calls) >= width).all(axis=1)]
        values = scan(t, y, clear, width, 0.8)[0]
        top = np.nanargmax(values)
        yield [
            trim,
            width,
            stamp(start),
            stamp(clear[top]),
            round(values[top], 5),
            int(values[top] > level),
        ]


def matched_scores(target, controls):
    matched = [(r[0], controls[compatible(r, controls, 1.25), 0]) for r in target]
    matches = [(s, c) for s, c in matched if len(c)]
    return len(matches), sum(s > np.median(c) for s, c in matches), sum(s > c.max() for s, c in matches)


def scores(t, x, starts, width):
    result = np.column_stack([scan(t, y, starts, width, 0.8)[0] for y in x.T])
    if not np.isfinite(result).all():
        raise ValueError("Incomplete coverage for one or more channels")
    return result


def replay(check):
    sys.path.insert(0, str(HERE.parents[1]))
    source = next(r for r in read("../ignitions.csv") if r["site"] == "15")
    voice = read("voice.csv")
    times = np.array([utc(r["get"][4:].replace(":", "")) for r in voice])
    calls = times[[r["counting"] == "1" for r in voice]]
    t, sp, lp = series(source, utc("3642") + 5)
    raw, rail = changes(sp, lp)
    rows, speech, checks, separate = [], [], [], []
    intervals = {k: INTERVALS[k] for k in ("turn", "treadle", "all")}
    intervals["full"] = ("1757", "3642")
    for trim, width in product((0, 1), (10, 5)):
        x = np.where(rail[:, None], np.nan, raw) if trim else raw
        targets = {shift: scores(t, x, calls + shift, width) for shift in range(-3, 4)}
        for name, (a, b) in intervals.items():
            starts = distinct(t, utc(a), utc(b), width)
            controls = scores(t, x, starts, width)
            peak = controls[:, 0].argmax()
            level = controls[peak, 0]
            when = starts[peak]
            time = stamp(when) + f".{round(when * 1000) % 1000:03d}"
            for shift, target in targets.items():
                above = int((target[:, 0] > level).sum())
                rows.append(
                    [
                        name,
                        trim,
                        width,
                        shift,
                        len(starts),
                        time,
                        round(level, 5),
                        above,
                        *matched_scores(target, controls),
                    ]
                )
            if name != "full":
                continue
            if check and not trim:
                verify_grid(t, x[:, 0], width, starts, level)
            speech.extend(other_speech(t, x[:, 0], times, calls, trim, width, level))
            checks.extend(between(t, x[:, 0], calls, trim, width, level))
            for shift, target in targets.items():
                for keep in disjoint(calls + shift, width, utc(a)):
                    above = int((target[keep, 0] > level).sum())
                    labels = " ".join(stamp(calls[i]) for i in keep)
                    separate.append([trim, width, shift, len(keep), above, labels])
    table(separate, "disjoint.csv", "trim width shift n above call_utc", check)
    table(speech, "threshold.csv", "trim width utc role score above_full_max", check)
    table(checks, "between.csv", "trim width begin_utc strongest_second max_clear above_full_max", check)
    table(
        rows,
        "edges.csv",
        "job trim width shift windows earliest_max max_sp above matched above_matched_median above_matched_max",
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
