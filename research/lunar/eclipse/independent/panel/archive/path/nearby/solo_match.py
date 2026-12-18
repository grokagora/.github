# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Transfer the three-axis comparison to station work on August 1."""

import argparse
from datetime import datetime, timedelta

import numpy as np
from match import compatible, sample, scores, utc
from motion import HERE, LP_WORDS, TAPE_WORDS, frames, stamp, table
from pause import SP_WORDS
from rotations import END, STOP, ratios, summary
from shape import read
from solo import CALLS, LIFTS, ZERO

BEGIN = 16 * 3600 + 58 * 60 + 42
LAST = 17 * 3600 + 30 * 60 + 16


def gain(check):
    from commands import HADLEY
    from commands import frames as telemetry

    tape = next(row for row in read("../ignitions.csv") if row["site"] == "15")
    rows = []
    for day, source, begin, end in [(1, HADLEY, BEGIN, ZERO + 121), (2, tape, utc("0936"), STOP)]:
        midnight = datetime(1971, 8, day)
        for t, reason, code, slot, value, _ in telemetry(
            source, midnight + timedelta(seconds=begin), midnight + timedelta(seconds=end)
        ):
            if not reason and (slot in (23, 38, 54, 68) or code):
                rows.append(
                    [
                        t.isoformat(timespec="milliseconds"),
                        slot,
                        value,
                        format(code, "03o") if code else "",
                    ]
                )
    table(rows, "effort_gain.csv", "utc slot value accepted_octal", check)


def replay(check):
    t, fields, _, ok = frames(HERE.parents[1], unpack=True)
    sp = fields[ok][:, [TAPE_WORDS.index(i) for i in SP_WORDS]]
    lp = fields[ok][:, [TAPE_WORDS.index(i) for i in LP_WORDS]].reshape(-1, 4, 3)
    starts = np.arange(BEGIN, LAST - 9)
    station = scores(starts, t[ok], sp, lp)
    local = scores(ZERO + CALLS - 5, t[ok], sp, lp)
    efforts = local[np.isin(CALLS, LIFTS)]
    clear = (abs(CALLS[:, None] - LIFTS) >= 10).all(axis=1)
    other = local[clear]
    counts = np.array(
        [utc(r["get"][4:].replace(":", "")) for r in read("voice.csv") if r["counting"] == "1"]
    )
    joint = sample(counts, STOP)
    later = np.arange(END + 10, STOP - 9, 10)
    after = sample(later, STOP)
    if not np.all(np.isfinite(np.vstack([local, joint, after]))):
        raise ValueError("Recheck coverage for extraction")
    detail, results = [], []

    def compare(group, calls, targets, pool, times, controls, shift, factor):
        ok = np.isfinite(controls).all(axis=1)
        valid = controls[ok]
        values = ratios(targets, valid, factor)
        results.append([group, pool, shift, factor, len(controls), len(valid), *summary(values)])
        if shift or factor != 1.25:
            return
        for start, row, ratio in zip(calls, targets, values, strict=True):
            indices = compatible(row, valid, factor)
            n = int(indices.sum())
            matches = " ".join(stamp(t) for t in times[ok][indices])
            detail.append(
                [
                    group,
                    stamp(start),
                    pool,
                    *np.round(row, 5),
                    n,
                    round(row[0] / ratio, 5) if n else "",
                    round(ratio, 5) if n else "",
                    matches,
                ]
            )

    for factor in (1.25, 1.15, 1.5):
        for shift in range(10):
            times = starts[shift::10]
            control = station[shift::10]
            compare("solo", ZERO + LIFTS, efforts, "station", times, control, shift, factor)
            compare("joint", counts, joint, "station", times, control, shift, factor)
            stable = times >= 17 * 3600 + 15
            compare(
                "solo", ZERO + LIFTS, efforts, "stable", times[stable], control[stable], shift, factor
            )
            compare("joint", counts, joint, "stable", times[stable], control[stable], shift, factor)
        compare("solo", ZERO + LIFTS, efforts, "other", ZERO + CALLS[clear] - 5, other, 0, factor)
        compare("solo", ZERO + LIFTS, efforts, "after", later, after, 0, factor)
    table(
        results,
        "solo_match.csv",
        "group pool shift factor windows valid targets matched wins ratio",
        check,
    )
    table(detail, "solo_axes.csv", "group call_utc pool sp x y z n median_sp ratio match_starts", check)
    gain(check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
