# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Diagnose a flat sensor and component dependence after the frozen November test."""

import argparse
from itertools import groupby

import numpy as np

from survey import configure, save_local

configure()
from transfer import CHANNELS, signal_a7, template, templates, trace
from flanks.run import station_curve
from signal_a7 import RATE, START, aligned, normalized, seconds
from specificity.run import LAG, compare, library, record, segments

signal_a7.trace = trace
from audit import audit, observed

DAY = "1975-305"
ANCHOR = 646.25


def component_results(stack):
    for station in CHANNELS:
        data, bad = aligned(DAY, station)
        late = template(station)
        channels = CHANNELS[station]
        choices = [[k] for k in range(len(channels))]
        choices.append(list(range(len(channels))))
        if len(channels) == 3:
            choices.extend([[0, 1], [1, 2], [0, 2]])
        spans = []
        for ch in channels:
            t, raw, *_ = observed(DAY, station, ch, ANCHOR)
            valid = (t >= 120) & (t < 1140) & (raw >= 0)
            spans.append(int(np.ptp(raw[valid])))
        for indices in choices:
            used = [channels[k] for k in indices]
            curves = [station_curve((data[indices], bad), ref[indices], START)
                      for ref in (stack[station], late)]
            i = round(ANCHOR * RATE)
            j = i + 540 * RATE
            a, b = curves
            ix = np.arange(i % RATE, len(a) - j + i, RATE)
            ix = ix[abs(ix - i) >= 1200 * RATE]
            shifts = a[ix] + b[ix + j - i]
            shifts = shifts[np.isfinite(shifts)]
            high = np.count_nonzero(shifts >= a[i] + b[j])
            values = ("", "", "", "", "") if all(spans[k] == 0 for k in indices) else (
                f"{a[i]:.5f}", f"{b[j]:.5f}", len(shifts), high,
                f"{(high + 1)/(len(shifts) + 1):.8f}",
            )
            yield (station, " ".join(used), " ".join(str(spans[k]) for k in indices), *values)


def source_results():
    target = segments(record(DAY), ANCHOR, 0)
    subsets = {"omit_12z": [0, 1, *range(3, 9)], "omit_12xz": [1, *range(3, 9)],
               "omit_12": list(range(3, 9)), "omit_16_12z": [0, 1, 3, 4, 5],
               "omit_16_12xz": [1, 3, 4, 5], "only_15": [3, 4, 5]}
    for day, entries in groupby(library(), key=lambda item: item[0][:8]):
        data = record(day)
        for event, source in entries:
            ref = segments(data, seconds(event), LAG)
            for label, ix in subsets.items():
                values = (compare(normalized(target[:, ix]), ref[:, ix])
                          if ref is not None else [""] * 5)
                yield (label, event, source, *values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stack, _ = templates()
    header = ("station", "channels", "raw_spans", "early_z", "late_z", "shifts", "at_least", "tail")
    save_local("components.csv", header, component_results(stack), args.check)
    header = ("day", "anchor_s", "station", "channel", "mode", "start_s", "samples", "missing",
              "rail", "max_att_step_s", "retained_s", "rho_counts")
    raw_scores = [(*r[:-1], "" if r[2:4] == ("12", "mhz") else r[-1])
                  for r in audit(DAY, ANCHOR)]
    save_local("audit.csv", header, raw_scores, args.check)
    header = ("selection", "event", "source", "lag", "sign", "early", "late", "mean")
    save_local("comparison.csv", header, source_results(), args.check)


if __name__ == "__main__":
    main()
