"""Score unlabeled Apollo clips separately before searching for a shared delay."""

import argparse
import csv
import gzip
import io
import warnings
from itertools import chain

import numpy as np
from obspy import UTCDateTime, read

from distractors import CLOCK, add, sources
from learn import extract
from phase_fetch import intervals
from prepare import aligned
from transit import HERE, geometry, load, save
from transit_input import summarize
from untimed import SITES, evaluate, prepare, sweep

EXTRA = HERE / "phase-clips.csv.gz"
FIELDS = ["lag", "mean", "eligible", "hits", "pairs"]
GROUPS = ("original", "extended", "phase")


def phase_sources():
    for t, days, start, _, path in intervals():
        stream = read(str(path), format="MSEED") if path.stat().st_size else None
        for half in range(2):
            stamp = UTCDateTime(start) + half * 43200
            tag = f"{t.date()}{days * 24 + 12 * half - 6:+d}h"
            piece = stream.slice(stamp - 120, stamp + 43320) if stream else []
            for site in SITES:
                blocks = aligned(piece, site, stamp) if piece else None
                if blocks is None:
                    blocks = np.full((4320, 530), np.nan, dtype="f")
                yield tag, site, blocks


def build(check, timing):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        ["clip", "site", "method", "blocks", *(f"x{i}" for i in range(144))]
    )
    tables = [{} for _ in range(5)]
    times = []
    stamp = CLOCK()
    for tag, site, blocks in chain(sources(), phase_sources()):
        n = int(np.isfinite(blocks[1080:3240, 0]).sum())
        start = CLOCK()
        raw = extract(blocks, "energy")
        first = summarize(raw)
        times.append([tag, site, start - stamp, CLOCK() - start])
        if len(tag) > 10 and abs(int(tag[10:-1])) > 48:
            writer.writerow(
                [
                    tag,
                    site,
                    "energy",
                    n,
                    *(repr(float(x)) if np.isfinite(x) else "" for x in first),
                ]
            )
        for minute, table in enumerate(tables):
            skip = 6 * minute
            values = (
                summarize(np.pad(raw[skip:], (0, skip), constant_values=np.nan))
                if skip
                else first
            )
            table.setdefault(tag, {})[site, "energy"] = n, values
        stamp = CLOCK()
    payload = out.getvalue().encode()
    if check:
        if gzip.decompress(EXTRA.read_bytes()) != payload:
            raise ValueError(f"{EXTRA.name} differs")
    else:
        EXTRA.write_bytes(gzip.compress(payload, mtime=0))
    if timing:
        save(
            "shortlist-extraction.csv",
            ["clip", "site", "shared", "energy"],
            times,
            False,
        )
    return tables


def ordered(clips):
    _, counts, x = clips
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", "All-NaN slice")
        first = np.nanmedian(x[:, 42:60], axis=1) - np.nanmedian(x[:, :36], axis=1)
        last = np.nanmedian(x[:, 84:102], axis=1) - np.nanmedian(x[:, 108:], axis=1)
    score = np.minimum(first, last)
    eligible = np.flatnonzero((counts >= 1080) & np.isfinite(score))
    return eligible[np.argsort(-score[eligible], kind="stable")]


def shortlist(clips):
    return [
        tuple(v[ids[:10]] for v in group)
        for group, ids in ((c, ordered(c)) for c in clips)
    ]


def score(clips, targets):
    results = list(sweep(clips))
    rows = list(evaluate(clips, results, targets))
    best = max(range(len(rows)), key=lambda i: results[i][1])
    return rows, rows[best]


def shifted(tables, targets, check):
    rows = []
    for minute, data in enumerate(tables):
        clips = [prepare(data, site, "energy") for site in SITES]
        _, best = score(shortlist(clips), targets)
        rows.append([minute, *best])
        print("origin", minute, *best[:4])
    save("shortlist-grid.csv", ["start", *FIELDS], rows, check)


def run(check, timing, tables):
    targets = {d for d, s in geometry() if s == "16"}
    data = load()
    rows = []
    trials = []
    rankings = []
    for name in GROUPS:
        if name == "extended":
            add(data)
        elif name == "phase":
            add(data, EXTRA)
        clips = [prepare(data, site, "energy") for site in SITES]
        if name == "phase" and tables:
            for site, clip in zip(SITES, clips):
                rebuilt = prepare(tables[0], site, "energy")
                # Identical empty records tie in content order. Compare by clip ID.
                order = np.argsort(clip[0])
                other = np.argsort(rebuilt[0])
                for a, b in zip(clip, rebuilt):
                    np.testing.assert_array_equal(a[order], b[other])
        for site, clip in zip(SITES, clips):
            order = ordered(clip)
            for i, j in enumerate(order, 1):
                day = clip[0][j]
                rankings.append([name, site, i, day, int(day in targets)])
            print(
                name,
                site,
                len(clip[0]),
                len(order),
                [i for i, j in enumerate(order, 1) if clip[0][j] in targets],
            )
        selected = shortlist(clips)
        scores, best = score(selected, targets)
        rows.extend([name, *r] for r in scores)
        print(name, "screened", sum(r[2] for r in scores), *best, flush=True)
        if name == "phase":
            full, winner = score(clips, targets)
            save("all-pairs.csv", FIELDS, full, check)
            print(name, "all", sum(r[2] for r in full), *winner, flush=True)
        if timing:
            for i in range(4):
                for screen in (bool(i % 2), not i % 2):
                    start = CLOCK()
                    group = shortlist(clips) if screen else clips
                    ready = CLOCK()
                    result = list(sweep(group))
                    elapsed = CLOCK() - ready
                    trials.append(
                        [
                            name,
                            i,
                            int(screen),
                            ready - start,
                            elapsed,
                            sum(r[3] for r in result),
                        ]
                    )
    save("shortlist.csv", ["group", *FIELDS], rows, check)
    save("site-order.csv", ["group", "site", "rank", "clip", "target"], rankings, check)
    if timing:
        save(
            "shortlist-time.csv",
            ["group", "trial", "screened", "selection", "match", "pairs"],
            trials,
            False,
        )
    if tables:
        shifted(tables, targets, check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--time", action="store_true")
    args = parser.parse_args()
    tables = build(args.check, args.time) if args.build else None
    run(args.check, args.time, tables)
