"""Look for paired near-dark cells with daylight before and after each dip."""

import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from commands import frames
from readings import CHANNELS, shield_raw

MINUTE = timedelta(minutes=1)
SUN = set(shield_raw.SOLAR.values())


def screen(series):
    supported = 0
    lows = []
    for ch in sorted(SUN):
        ordered = sorted(set(series[ch]))
        times = [t for t, _ in ordered]
        for j, (t, value) in enumerate(ordered):
            a = bisect_left(times, t - 5 * MINUTE)
            b = bisect_right(times, t + 5 * MINUTE)
            if j - a < 3 or b - j - 1 < 3:
                continue
            before = median(x for _, x in ordered[a:j])
            after = median(x for _, x in ordered[j + 1 : b])
            if min(before, after) < 15:
                continue
            supported += 1
            if value <= 1:
                lows.append((t, ch, value, before, after))
    pairs = [
        row for row in sorted(lows) if any(c != row[1] and abs(t - row[0]) <= MINUTE for t, c, *_ in lows)
    ]
    return supported, lows, pairs


def stamp(t):
    return t.isoformat(timespec="milliseconds")


def scan(manifest, summary, matches):
    with manifest.open() as fp:
        sources = list(csv.DictReader(fp))
    results, examples, details = [], [], []
    for row in sources:
        site = int(row["site"])
        if site == 16:
            continue
        tape = shield_raw.fetch(row)
        with tape.open("rb") as fp:
            year = shield_raw.HEADER.unpack(fp.read(16))[4]
        series = defaultdict(list)
        for t, _, ch, x in shield_raw.decode(
            tape, site, year, datetime(year, 1, 1), datetime(year + 1, 1, 1), shield_raw.SOLAR, Counter()
        ):
            series[ch].append((t, x))
        supported, lows, pairs = screen(series)
        if site == 15 and manifest.name == "fresh.csv":
            for t, ch, value, before, after in lows:
                for u, flag, _, frame, x, receiver in frames(row, t-timedelta(seconds=2), t+timedelta(seconds=2)):
                    details.append([tape.name, stamp(t), stamp(u), receiver, frame, x, flag or ""])
        last = None
        episodes = 0
        for t, ch, value, before, after in pairs:
            if last is None or t - last >= 5 * MINUTE:
                episodes += 1
            examples.append([tape.name, episodes, stamp(t), ch, value, before, after])
            last = t
        results.append(
            [tape.name, site, sum(map(len, series.values())), supported, len(lows), len(pairs), episodes]
        )
    if manifest.name == "fresh.csv":
        save("context", "tape low_utc utc receiver frame count flag", details)
    save(summary, "tape site valid supported low paired episodes", results)
    save(matches, "tape episode utc channel count before after", examples)


def contrast(series, t, a, b, required):
    left = [x for s, x in series if t - b * MINUTE <= s < t - a * MINUTE]
    right = [x for s, x in series if t + a * MINUTE <= s < t + b * MINUTE]
    if min(len(left), len(right)) < required:
        return None
    return median(right) - median(left)


def ascent():
    records, scores = [], []
    with (HERE / "ignitions.csv").open() as fp:
        src = list(csv.DictReader(fp))
    for row in src:
        t = datetime.fromisoformat(row["utc"])
        series = defaultdict(list)
        for u, flag, cmd, f, x, receiver in frames(row, t - 60 * MINUTE, t + 60 * MINUTE):
            ch = CHANNELS.get(f) if not flag and x <= 255 else None
            if ch:
                series[ch].append((u, x))
            if ch or cmd is not None or flag:
                records.append(
                    [
                        row["site"],
                        stamp(u),
                        receiver,
                        ch or "",
                        x if ch else "",
                        f"{cmd:03o}" if cmd is not None else "",
                        flag or "",
                    ]
                )
        print(row["site"], "supported, low, pairs", screen(series))
        for ch, values in sorted(series.items()):
            for a, b, n in [(0, 5, 3), (10, 20, 6)]:
                target = contrast(values, t, a, b, n)
                tests = [contrast(values, t + k * MINUTE, a, b, n) for k in range(-40, 41)]
                usable = [v for v in tests if v is not None]
                rank = sum(abs(v) >= abs(target) for v in usable) if target is not None else None
                scores.append([row["site"], ch, a, b, target, rank, len(usable)])
    save("departures", "site utc receiver channel count accepted_octal flag", records)
    save("contrasts", "site channel inner_min outer_min change_count abs_at_least usable", scores)


def save(name, header, rows):
    with (HERE / f"{name}.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(header.split())
        out.writerows(rows)


if __name__ == "__main__":
    scan(HERE.parent / "stations.csv", "daylight", "pairs")
    scan(HERE / "fresh.csv", "repeat", "matches")
    ascent()
