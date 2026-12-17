"""Measure station delays and solar-cell dark intervals from a different telemetry word."""

import argparse
import csv
import gzip
import io
from collections import defaultdict
from datetime import datetime, timedelta
from statistics import StatisticsError, correlation, mean, median

from shield_raw import HERE, TARGETS, windows

LAGS = range(-60, 61)
CHANNELS = {"both": ("AT1", "AT2"), "AT1": ("AT1",), "AT2": ("AT2",),
            "power": ("AE8",), "light": ("AX4", "AX5", "AX6")}


def save(name, rows, check):
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    path = HERE / f"{name}.csv"
    if check:
        if path.read_text() != buf.getvalue():
            raise ValueError(f"{path.name} changed")
    else:
        path.write_text(buf.getvalue())


def load():
    origins = {t.date().isoformat(): t - timedelta(hours=6) for t in windows()}
    bins = defaultdict(list)
    with gzip.open(HERE / "shield-raw.csv.gz", "rt") as source:
        for r in csv.DictReader(source):
            t = datetime.fromisoformat(r["utc"])
            d = r["date"]
            i = int((t - origins[d]).total_seconds() // 60)
            if not 0 <= i < 720:
                raise ValueError(f"Outside clip at {t}")
            for channel, names in CHANNELS.items():
                if r["channel"] in names:
                    bins[d, r["site"], channel, i].append(int(r["count"]))
    return origins, {k: median(v) for k, v in bins.items()}


def present(values):
    return [x for x in values if x is not None]


def sweep(a, b):
    for lag in LAGS:
        pairs = [(a[i], b[i+lag]) for i in range(180, 540)
                 if a[i] is not None and b[i+lag] is not None]
        if len(pairs) < 270:
            continue
        try:
            yield lag, correlation(*zip(*pairs)), len(pairs)
        except StatisticsError:
            continue


def outside(series):
    return median(present(series[:180] + series[-180:]))


def darkness(series):
    threshold = outside(series) / 10
    if threshold <= 1:
        return None
    longest = start = last = None
    for i in range(180, 540):
        x = series[i]
        if x is None:
            continue
        if x > threshold:
            start = None
            continue
        if start is None or i - last > 3:
            start = i
        last = i
        if longest is None or i + 1 - start > longest[1] - longest[0]:
            longest = start, i + 1
    return longest


def summarize(check):
    origins, values = load()
    with (HERE.parent / "geometry/contacts.csv").open() as fp:
        contacts = {r["date"]: r for r in csv.DictReader(fp) if r["station"] == "S14"}
    curves = [["date", "channel", "lag", "r", "paired"]]
    peaks = [["date", "target", "channel", "drop14", "drop16", "lag", "r", "paired"]]
    light = [["date", "target", "baseline", "start", "end", "minutes", "in_error_s", "out_error_s"]]
    results = defaultdict(dict)
    for d, origin in origins.items():
        target = int(d in TARGETS)
        for channel in CHANNELS:
            a, b = ([values.get((d, site, channel, i)) for i in range(720)] for site in ("14", "16"))
            if channel == "light":
                run = darkness(a)
                lo = hi = delta_in = delta_out = ""
                duration = 0
                if run:
                    times = [origin + timedelta(minutes=i) for i in run]
                    lo, hi = [t.isoformat() + "Z" for t in times]
                    duration = run[1] - run[0]
                    if target:
                        delta_in, delta_out = [
                            int((t - datetime.fromisoformat(contacts[d][key][:-1])).total_seconds())
                            for t, key in zip(times, ("full_in_utc", "full_out_utc"))]
                light.append([d, target, outside(a), lo, hi, duration, delta_in, delta_out])
                continue
            drops = [outside(x) - median(present(x[330:390])) for x in (a, b)]
            rows = list(sweep(a, b))
            lag, best, n = max(rows, key=lambda x: x[1], default=("", None, ""))
            peaks.append([d, target, channel, *drops, lag, f"{best:.8f}" if best is not None else "", n])
            curves.extend([d, channel, l, f"{r:.8f}", m] for l, r, m in rows)
            for l, r, _ in rows:
                results[target, channel, l][d] = r

    for target in (0, 1):
        for channel in ("both", "AT1", "AT2", "power"):
            common = [(lag, mean(row.values())) for lag in LAGS
                      if len(row := results[target, channel, lag]) == len(TARGETS)]
            if common:
                lag, best = max(common, key=lambda pair: pair[1])
                print("target" if target else "control", channel, lag, round(best, 6))
                for l, r in common:
                    curves.append(["targets" if target else "controls", channel, l, f"{r:.8f}", ""])
    save("shield-peaks", peaks, check)
    save("shield-light", light, check)
    save("shield-correlations", curves, check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    summarize(parser.parse_args().check)
