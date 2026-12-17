"""Apply the frozen rules, group by date, and collect interleaved timing trials."""

import argparse
import csv
import gzip
import io
import json
import random
import time
from datetime import datetime
from statistics import median

import numpy as np

from learn import HERE, STATIONS, aggregate, extract, inputs, moons, station_scores


def save(name, header, rows, check=False):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows([header, *rows])
    dest = HERE / (name + ".csv")
    if check:
        if buf.getvalue() != dest.read_text():
            raise ValueError(f"{name} differs")
        return
    dest.write_text(buf.getvalue())


def windows():
    for s in STATIONS:
        file = HERE.parent / "replication/five/calendar" / f"sp{s}.csv.gz"
        with gzip.open(file, "rt") as source:
            yield (
                s,
                [
                    datetime.strptime(r["Start"], "%d/%m/%Y %H:%M")
                    for r in csv.DictReader(source)
                    if r["Start"] != "NaT"
                ],
            )


def ranks(part, data, rules, check):
    index = [(d, s, x) for d, kind, sites in data for s, x in sites.items()]
    grouped = {d: sites for d, kind, sites in data}
    measured = []
    summaries = []
    for method, spec in rules.items():
        values = np.stack([extract(x, spec["input"]) for d, s, x in index])
        scores = station_scores(values, spec)
        per_site = {(d, s): float(score) for (d, s, x), score in zip(index, scores, strict=True)}
        for d, kind, sites in data:
            active = [per_site[d, s] for s in sites]
            total = aggregate(np.array(active), spec["pool"]) if active else -2
            record = [f"{per_site[d, s]:.8f}" if s in sites else "" for s in STATIONS]
            measured.append((method, d, *record))
            summaries.append((method, d, kind, len(sites), f"{total:.8f}"))
    catalogs = dict(windows())
    for t, kind in moons(part):
        d = str(t.date())
        sites = grouped[d]
        delta = [abs((a - t).total_seconds()) for s in sites for a in catalogs[s]]
        diff = sum(1 if x < 10800 else -1 for x in delta if x < 21600)
        summaries.append(("catalog", d, kind, len(sites), f"{diff / max(len(sites), 1):.8f}"))
    save(part + "_sites", ("method", "day", "s14", "s15", "s16"), measured, check)
    ranked = []
    for name in (*rules, "catalog"):

        def order(r):
            return r[3] < (2 if part == "test" else 1), -float(r[4]), r[1]

        rows = sorted((r for r in summaries if r[0] == name), key=order)
        ranked.extend((*r, i + 1) for i, r in enumerate(rows))
        print(name, [(r[1], i + 1) for i, r in enumerate(rows) if r[2] == "T"])
    save(part + "_ranks", ("method", "day", "kind", "stations", "score", "rank"), ranked, check)


def timed(data, rules):
    samples = [x for _, _, sites in data for x in sites.values()]
    generator = random.Random(5291)
    results = []
    for trial in range(8):
        for name in generator.sample(list(rules), len(rules)):
            spec = rules[name]
            start = time.perf_counter_ns()
            values = np.stack([extract(x, spec["input"]) for x in samples])
            feature = time.perf_counter_ns()
            scores = station_scores(values, spec)
            finish = time.perf_counter_ns()
            if not np.all(np.isfinite(scores)):
                raise ValueError("Invalid benchmark")
            if trial:
                results.append((trial, name, len(samples), feature - start, finish - start))
            del values, scores
    for name in rules:
        print(name, [round(median(r[i] for r in results if r[1] == name) / 1e6, 3) for i in [3, 4]])
    save("timing", ("trial", "method", "traces", "feature_ns", "through_contrast_ns"), results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("train", "test"))
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--time", action="store_true")
    args = parser.parse_args()
    rules = json.loads((HERE / "rules.json").read_text())
    data = list(inputs(args.part))
    ranks(args.part, data, rules, args.check)
    if args.time:
        timed(data, rules)
