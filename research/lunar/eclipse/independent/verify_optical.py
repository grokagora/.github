"""Recompute the housekeeping and solar-cell tables from the two archived extracts."""

import csv
import gzip
from collections import defaultdict
from datetime import datetime, timedelta
from math import fsum, sqrt, sumprod
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
MINUTE = timedelta(minutes=1)
LAGS = range(-60, 61)
FRAMES = {"AT1": 27, "AT2": 42, "AE8": 35, "AX4": 84, "AX5": 26, "AX6": 41}


def rows(name):
    with (HERE / name).open() as fp:
        return list(csv.DictReader(fp))


def compare(name, expected, keys):
    with (HERE / name).open() as fp:
        reader = csv.reader(fp)
        next(reader)
        found = set()
        for row in reader:
            key = tuple(row[:keys])
            if key not in expected or key in found:
                raise ValueError(f"{name} unexpected or repeated key {key}")
            found.add(key)
            for x, y in zip(row[keys:], expected[key], strict=True):
                if str(y) == x or (isinstance(y, (int, float)) and float(x) == y):
                    continue
                raise ValueError(f"{name} mismatch for {key}: {row[keys:]} vs {expected[key]}")
        if found != expected.keys():
            raise ValueError(f"{name} missing {expected.keys() - found}")
    print("Verified", len(found), "rows in", name)


def signals(moons):
    bins = defaultdict(lambda: defaultdict(list))
    for name in ("shield", "optical"):
        with gzip.open(HERE / f"{name}-raw.csv.gz", "rt") as fp:
            reader = csv.reader(fp)
            if next(reader) != ["date", "site", "utc", "channel", "count", "frame", "tape"]:
                raise ValueError("Unexpected archive columns")
            for day, site, time, channel, value, frame, _ in reader:
                minute = (datetime.fromisoformat(time) - moons[day]) // MINUTE
                if (
                    not -360 <= minute < 360
                    or FRAMES[channel] != int(frame)
                    or not 0 <= int(value) <= 255
                ):
                    raise ValueError(f"Bad sample at {time} S{site} {channel}")
                if channel.startswith("AX"):
                    if site != "12" or channel == "AX5":
                        bins[day, site, "light"][minute].append(int(value))
                elif name == "shield":
                    key = "power" if channel == "AE8" else channel
                    bins[day, site, key][minute].append(int(value))
                    if key != "power":
                        bins[day, site, "both"][minute].append(int(value))
    return {key: {i: median(v) for i, v in data.items()} for key, data in bins.items()}


def outside(series):
    values = [v for i, v in series.items() if not -180 <= i < 180]
    return median(values) if values else 0


def dark(series, moon):
    base = outside(series)
    central = sorted(i for i in series if -180 <= i < 180)
    intervals = []
    previous = None
    for i in central:
        if base <= 10 or 10 * series[i] > base:
            previous = None
            continue
        if previous is None or i - previous > 3:
            intervals.append([i, i])
        else:
            intervals[-1][1] = i
        previous = i
    if not intervals:
        return base, len(central), None, None, 0, None
    first, last = max(intervals, key=lambda span: span[1] - span[0])
    count = last - first + 1
    start, end = moon + first * MINUTE, moon + (last + 1) * MINUTE
    before = any(series.get(first - j, 0) * 10 > base for j in (1, 2, 3))
    after = any(series.get(last + j, 0) * 10 > base for j in (1, 2, 3))
    ok = len(central) >= 270 and count >= 30 and before and after
    return base, len(central), start, end, count, start + (end - start) / 2 if ok else None


def utc(t):
    return t.isoformat() + "Z" if t else ""


def optical(data, moons, contacts):
    expected, residuals = {}, {}
    for day, site in contacts:
        if site not in ("12", "14", "15"):
            continue
        series = data.get((day, site, "light"), {})
        base, n, start, end, count, mid = dark(series, moons[day])
        if mid:
            entry, exit_time = contacts[day, site]
            residuals[day, site] = mid - (entry + (exit_time - entry) / 2)
        label = "AX5" if site == "12" else "pooled"
        expected[day, site] = (
            label,
            base,
            n,
            utc(start),
            utc(end),
            count,
            int(mid is not None),
            utc(mid),
        )
    compare("optical-times.csv", expected, 2)
    shared = {day for day, site in expected if site == "15" and (day, "12") in expected}
    if len(shared) != 6:
        raise ValueError("Expected six shared eclipse dates")
    for site in ("12", "15"):
        errors = [residuals[d, site] for d in shared if (d, site) in residuals]
        hits = sum(abs(e - MINUTE) <= 2 * MINUTE for e in errors)
        raw = sum(abs(e) <= 2 * MINUTE for e in errors)
        print(f"Apollo {site} midpoint hits {hits}/6 corrected and {raw}/6 uncorrected")


def sweep(x, y):
    # Doubling the one-minute medians makes the Pearson sums exact integers.
    a = {i: int(2 * v) for i, v in x.items() if -180 <= i < 180}
    b = {i: int(2 * v) for i, v in y.items()}
    for lag in LAGS:
        pairs = [(v, b[i + lag]) for i, v in a.items() if i + lag in b]
        n = len(pairs)
        if n < 270:
            continue
        u, v = zip(*pairs)
        su, sv = sum(u), sum(v)
        denom = (n * sumprod(u, u) - su**2) * (n * sumprod(v, v) - sv**2)
        if denom:
            yield lag, (n * sumprod(u, v) - su * sv) / sqrt(denom), n


def shield(data, moons, contacts, eclipses):
    targets = {day for day, site in contacts if site == "14" and (day, "16") in contacts}
    controls = {max(d for d in moons if d < t and d not in eclipses) for t in targets}
    if len(targets) != 5 or len(controls) != 5:
        raise ValueError("Expected five eclipse dates and five controls")
    peaks, curves, light = {}, {}, {}
    samples = defaultdict(list)
    for day in sorted(targets | controls):
        target = str(int(day in targets))
        base, _, start, end, count, _ = dark(data[day, "14", "light"], moons[day])
        errors = ("", "")
        if day in targets and start:
            errors = tuple(
                int((t - u).total_seconds()) for t, u in zip((start, end), contacts[day, "14"])
            )
        light[(day,)] = (int(target), base, utc(start), utc(end), count, *errors)
        for channel in ("both", "AT1", "AT2", "power"):
            series = [data[day, site, channel] for site in ("14", "16")]
            drops = [outside(s) - median(v for i, v in s.items() if -30 <= i < 30) for s in series]
            trials = list(sweep(*series))
            for lag, r, n in trials:
                curves[day, channel, str(lag)] = (f"{r:.8f}", n)
                samples["targets" if day in targets else "controls", channel, lag].append(r)
            peak = ("", "", "")
            if trials:
                lag, r, n = max(trials, key=lambda row: row[1])
                peak = lag, f"{r:.8f}", n
            peaks[day, target, channel] = (*drops, *peak)
    common = {}
    for (group, channel, lag), values in samples.items():
        if len(values) == 5:
            avg = fsum(values) / 5
            curves[group, channel, str(lag)] = (f"{avg:.8f}", "")
            if group == "targets" and channel == "both":
                common[lag] = avg
    compare("shield-light.csv", light, 1)
    compare("shield-peaks.csv", peaks, 3)
    compare("shield-correlations.csv", curves, 3)
    hits = sum(
        count >= 30 and abs(a) <= 900 and abs(b) <= 900
        for target, _, _, _, count, a, b in light.values()
        if target
    )
    print(f"Apollo 14 simultaneous entry and exit hits {hits}/5")
    winner = max(sorted(common), key=common.get)
    print(f"Pooled optimum {winner:+} minutes, r={common[winner]:.8f}, r(+15)={common[15]:.8f}")


def main():
    calendar = rows("../moons.csv")
    eclipses = {r["full_moon_ut"][:10] for r in calendar if r["kind"]}
    moons = {r["full_moon_ut"][:10]: datetime.fromisoformat(r["full_moon_ut"]) for r in calendar}
    contacts = {
        (r["date"], r["station"][1:]): tuple(
            datetime.fromisoformat(r[k][:-1]) for k in ("full_in_utc", "full_out_utc")
        )
        for r in rows("../geometry/contacts.csv")
        if r["deployed"] == "1" and r["full_in_utc"]
    }
    data = signals(moons)
    optical(data, moons, contacts)
    shield(data, moons, contacts, eclipses)


if __name__ == "__main__":
    main()
