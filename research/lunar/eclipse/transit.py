"""Estimate relative timing of the change in vibration levels at two Apollo sites."""

import argparse
import csv
import gzip
import io
import math
import statistics
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
START = {"15": "1971-08-06", "16": "1972-04-22"}
FIXED = {"15": 10, "16": 15}
SHIFTS = range(-60, 61, 5)


def load():
    data = {}
    with gzip.open(HERE / "transit-input.csv.gz", "rt") as fp:
        rows = csv.reader(fp)
        next(rows)
        for day, site, method, count, *fields in rows:
            values = [float(x) if x else None for x in fields]
            record = data.setdefault(day, {})
            record[site, method] = int(count), values
            if method == "band":
                valid = [x for x in values if x is not None]
                level = statistics.median(valid) if valid else 0
                bits = [int(x > level) if x is not None else None for x in values]
                record[site, "bit"] = int(count), bits
    return data


def scan(left, right, start=36, stop=108):
    size = stop - start
    minimum = size
    scores = {}
    for shift in SHIFTS:
        j = shift // 5
        a = b = aa = bb = ab = n = 0
        for x, y in zip(left[start:stop], right[start + j : stop + j]):
            if x is None or y is None:
                continue
            n += 1
            a += x
            b += y
            aa += x * x
            bb += y * y
            ab += x * y
        if n * 4 < 3 * size or n * aa <= a * a or n * bb <= b * b:
            return None
        minimum = min(minimum, n)
        scores[shift] = (n * ab - a * b) / math.sqrt(
            (n * aa - a * a) * (n * bb - b * b)
        )
    return max(scores, key=scores.get), scores, minimum


def rank(data, site, method):
    rows = []
    for day, signals in data.items():
        if day < START[site]:
            continue
        n, left = signals["14", method]
        m, right = signals[site, method]
        result = scan(left, right) if min(n, m) >= 1080 else None
        if not result:
            rows.append([day, site, method, *[""] * 6])
            continue
        lag, scores, minimum = result
        rows.append(
            [
                day,
                site,
                method,
                "",
                lag,
                f"{scores[lag]:.8f}",
                f"{scores[0]:.8f}",
                f"{scores[FIXED[site]]:.8f}",
                minimum,
            ]
        )
    for i, row in enumerate(
        sorted((r for r in rows if r[5]), key=lambda r: -float(r[5])), 1
    ):
        row[3] = i
    return rows


def geometry():
    with (HERE / "geometry/contacts.csv").open() as fp:
        sites = {
            (r["date"], r["station"][1:]): r
            for r in csv.DictReader(fp)
            if r["full_in_utc"] and int(r["deployed"])
        }
    result = {}
    for day, site in sites:
        if site not in START or (day, "14") not in sites:
            continue
        delays = []
        for field in ("half_in_utc", "half_out_utc"):
            dt = datetime.fromisoformat(
                sites[day, site][field]
            ) - datetime.fromisoformat(sites[day, "14"][field])
            delays.append(int(dt.total_seconds()))
        result[day, site] = delays
    return result


def timings(data, targets):
    for (day, site), (entry, exit_) in targets.items():
        signals = data[day]
        n, left = signals["14", "band"]
        m, right = signals[site, "band"]
        row = [day, site, entry, exit_]
        for lo, hi in [(36, 108), (36, 72), (72, 108)]:
            result = scan(left, right, lo, hi) if min(n, m) >= 1080 else None
            row.append(result[0] if result else "")
        yield row


def save(name, fields, rows, check):
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows([fields, *rows])
    path = HERE / name
    if check:
        if path.read_text() != out.getvalue():
            raise ValueError(f"{name} differs")
    else:
        path.write_text(out.getvalue())


def report(data, check):
    targets = geometry()
    scores = []
    for site in START:
        for method in ["band", "energy", "bit"]:
            rows = rank(data, site, method)
            scores.extend(rows)
            print(site, method, sum(bool(r[3]) for r in rows), "eligible")
            for column in [5, 6, 7]:
                order = sorted(
                    (r for r in rows if r[3]), key=lambda r: -float(r[column])
                )
                ranks = {r[0]: i for i, r in enumerate(order, 1)}
                print(
                    ["peak", "zero", "fixed"][column - 5],
                    [ranks.get(day) for day, s in targets if s == site],
                )
    save(
        "transit-ranks.csv",
        ["date", "site", "method", "rank", "lag", "peak", "zero", "fixed", "valid"],
        scores,
        check,
    )
    times = list(timings(data, targets))
    save(
        "transit-times.csv",
        ["date", "site", "entry_s", "exit_s", "lag_min", "first_min", "last_min"],
        times,
        check,
    )
    for site in START:
        subset = [r for r in times if r[1] == site and r[4] != ""]
        errors = [
            [abs((a + b) / 120 - delay) for _, _, a, b, lag, _, _ in subset]
            for delay in (0, FIXED[site])
        ]
        observed = [abs((a + b) / 120 - lag) for _, _, a, b, lag, _, _ in subset]
        print(
            site,
            "within ten",
            sum(x <= 10 for x in observed),
            "mean errors measured, zero, fixed",
            *(round(statistics.mean(v), 2) for v in [observed, *errors]),
        )


def benchmark(data):
    trials = {"band": [], "bit": []}
    for i in range(12):
        for method in list(trials) if i % 2 else list(reversed(trials)):
            start = time.perf_counter_ns()
            rank(data, "15", method)
            trials[method].append(time.perf_counter_ns() - start)
    for method, ns in trials.items():
        print(method, "median ms", statistics.median(ns) / 1e6, ns)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--time", action="store_true")
    args = parser.parse_args()
    data = load()
    report(data, args.check)
    if args.time:
        benchmark(data)
