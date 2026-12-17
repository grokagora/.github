"""Find a peak time inside each unlabeled 72-hour recording."""

import argparse
import csv
import json
import time
from datetime import datetime, timedelta

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from obspy import UTCDateTime, read

from learn import STATS, aggregate, contrasts, extract, summaries
from prepare import BLOCKS, HERE, STATIONS, aligned, moons
from rank import save
from wide_fetch import begin, path

METHODS = ("search", "adjacent", "uniform")


def chunks(stream, start, station):
    for i in range(6):
        epoch = start + i * 43200
        sample = stream.slice(epoch - 120, epoch + 43320)
        block = aligned(sample, station, epoch)
        yield block if block is not None else np.full((BLOCKS, 530), np.nan, dtype="f")


def prepare(t):
    stream = read(str(path(t)), format="MSEED")
    start = UTCDateTime(begin(t))
    return [np.concatenate(list(chunks(stream, start, s))) for s in STATIONS]


def scan(records, rules):
    counts = np.stack([np.isfinite(x[:, 0]).reshape(144, 180).sum(axis=1) for x in records])
    windows = sliding_window_view(counts, 24, axis=1)
    inner = windows[:, :, 6:18].sum(axis=2)
    eligible = (inner >= 1080) & (windows.sum(axis=2) - inner >= 1080)
    for name in METHODS:
        spec = rules[name]
        pairs = np.stack([extract(x, spec["input"]) for x in records])
        bins = summaries(pairs.reshape(3 * 6, 720))[STATS.index(spec["stat"])].reshape(3, 144)
        scores = contrasts(sliding_window_view(bins, 24, axis=1), spec["inner"], spec["outer"])
        for i in range(121):
            good = eligible[:, i]
            total = aggregate(scores[good, i], spec["pool"]) if good.sum() >= 2 else -2
            per_station = [
                f"{value:.8f}" if ok else "" for value, ok in zip(scores[:, i], good, strict=True)
            ]
            yield name, i, int(good.sum()), *per_station, f"{total:.8f}"


def times():
    with (HERE / "moons.csv").open() as source:
        return {
            r["full_moon_ut"][:10]: datetime.fromisoformat(r["maximum"])
            for r in csv.DictReader(source)
            if r["maximum"]
        }


def offsets(when, target):
    return int((when - target).total_seconds()) if target else ""


def main(check, stream):
    rules = json.loads((HERE / "rules.json").read_text())
    truth = times()
    trials = []
    peaks = {key: [] for key in METHODS}
    for t, kind in moons("test"):
        day = t.date().isoformat()
        deadline = time.monotonic() + 300
        while stream and not path(t).exists() and time.monotonic() < deadline:
            time.sleep(2)
        start = time.perf_counter()
        x = prepare(t)
        split = time.perf_counter()
        values = list(scan(x, rules))
        del x
        trials.extend((day, *row) for row in values)
        print(day, round(split - start, 4), round(time.perf_counter() - split, 4), flush=True)
        for name in METHODS:
            best = max((r for r in values if r[0] == name), key=lambda r: float(r[-1]))
            center = begin(t) + timedelta(minutes=360 + 30 * best[1])
            midpoint = begin(t) + timedelta(hours=36)
            target = truth.get(day)
            peaks[name].append(
                (
                    name,
                    day,
                    kind,
                    begin(t).isoformat(),
                    best[1],
                    best[-1],
                    center.isoformat(),
                    offsets(center, target),
                    offsets(midpoint, target),
                )
            )
    save("sweep", ("day", "method", "slot", "sites", "s14", "s15", "s16", "score"), trials, check)
    ranked = []
    for group in peaks.values():
        group.sort(key=lambda r: (-float(r[5]), r[1]))
        ranked.extend((*r, i + 1) for i, r in enumerate(group))
    save(
        "wide",
        (
            "method",
            "day",
            "kind",
            "begin",
            "slot",
            "score",
            "center",
            "error_s",
            "midpoint_s",
            "rank",
        ),
        ranked,
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--stream", action="store_true")
    args = parser.parse_args()
    main(args.check, args.stream)
