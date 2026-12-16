"""Audit raw and catalog evidence for the strict long-period matches."""

import argparse
from datetime import datetime
from itertools import groupby

import numpy as np

from acquire_checks import path
from validate_long import load
from scan_gap import HERE, RATE, STATIONS, WINDOWS, lookup, records, save, signal_a7, stacks
from stacks import HORIZONTAL, VERTICAL, configure
from train import WIDTH, classify, normalized, rows, seconds, window
import diagnostics
from rivals import library, compare, segments


def decisions():
    cases = rows(HERE / "challenge.csv")
    lp = [
        {(r["day"], r["anchor_s"]): r for r in rows(HERE / (stage + ".csv"))}
        for stage in ("horizontal", "vertical")
    ]
    sp = {(r["day"], r["anchor_s"], r["station"]): r for r in rows(HERE / "short.csv")}
    for row in cases:
        key = row["day"], row["anchor_s"]
        primary = row["primary"] == "1"
        success = primary and all(part[key]["meets_80"] == "1" for part in lp)
        strict = all(part[key]["meets_192"] == "1" for part in lp)
        sites = sum(int(sp[key + (s,)]["passes"]) for s in ("14", "15", "16"))
        utc = datetime.strptime(key[0], "%Y-%j").date().isoformat()
        sec = float(key[1])
        stamp = f"{utc}T{int(sec // 3600):02}:{int(sec // 60) % 60:02}:{sec % 60:06.3f}Z"
        yield (
            *key,
            stamp,
            row["family"],
            row["pool"],
            row["primary"],
            int(success),
            int(strict),
            sites,
            int(strict and sites == 3),
        )


def select():
    matched = {(r[0], r[1]) for r in decisions() if r[7]}
    for row in rows(HERE / "challenge.csv"):
        key = row["day"], row["anchor_s"]
        if key in matched:
            yield {**row, "id": key[0], "aligned_s": key[1]}


def station_day(day):
    raw = load(path("long", day), False)
    return lookup(raw, datetime.strptime(day, "%Y-%j").date())


def components(targets, hardware):
    for stations, channels, intervals in [
        (("12", "14", "15", "16"), HORIZONTAL, WINDOWS),
        (("12", "15", "16"), VERTICAL, (120,)),
    ]:
        templates, _ = stacks(stations, channels, intervals)
        for r in targets:
            day = r["day"]
            diagnostics.trace = signal_a7.trace = station_day(day)
            anchor = round(float(r["anchor_s"]) * RATE)
            for site, data in zip(stations, records(day, stations), strict=True):
                keep = diagnostics.keep_times(day, site, hardware)
                for j, channel in enumerate(channels):
                    clean, rails = diagnostics.off_rails(day, site, channel)
                    for start in intervals:
                        begin = anchor + start * RATE
                        ix = slice(begin, begin + WIDTH)
                        q = int(r["sign"]) * window([data], anchor, start)[j]
                        ref = templates[r["family"], site, start][j]
                        mask = keep[ix] & clean[ix]
                        yield (
                            day,
                            r["anchor_s"],
                            site,
                            channel,
                            start,
                            int(rails[ix].sum()),
                            mask.sum() / RATE,
                            diagnostics.corr(q, ref, mask),
                        )


def comparisons(targets):
    configure(STATIONS, HORIZONTAL)
    tests = []
    for r in targets:
        day = r["day"]
        signal_a7.trace = station_day(day)
        q = segments(day, round(float(r["anchor_s"]) * RATE), 0)
        tests.append(((day, r["anchor_s"], r["family"]), normalized(q)))
    configure(STATIONS, HORIZONTAL)
    exclude = {r["event"] for r in rows(HERE.parent / "offsets.csv")}
    examples = sorted(
        (k, f) for k, f in set(library()) | set(classify.VALIDATION.items()) if k not in exclude
    )
    for day, entries in groupby(examples, key=lambda item: item[0][:8]):
        data = records(day)
        for event, family in entries:
            blocks = [window(data, seconds(event) * RATE, start, 180 * RATE) for start in WINDOWS]
            if any(x is None for x in blocks):
                continue
            reference = np.vstack(blocks)
            for key, query in tests:
                yield (*key, event, family, *compare(query, reference))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    tests = list(select())
    header = (
        "day",
        "anchor_s",
        "utc",
        "family",
        "pool",
        "primary",
        "primary_pass",
        "strict_long",
        "short_sites",
        "all",
    )
    save("decisions", header, decisions(), args.check)
    flags = diagnostics.equipment(tests)
    header = ("day", "anchor_s", "table", "event", "type", "start", "end", "offset_s", "overlap")
    save("overlaps", header, diagnostics.catalogs(tests, flags), args.check)
    header = (
        "day",
        "anchor_s",
        "station",
        "channel",
        "start_s",
        "rails",
        "retained_s",
        "clean_correlation",
    )
    save("components", header, components(tests, flags), args.check)
    header = (
        "day",
        "anchor_s",
        "family",
        "event",
        "source",
        "lag_s",
        "sign",
        "early",
        "late",
        "mean",
    )
    save("rivals", header, comparisons(tests), args.check)
