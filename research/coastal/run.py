"""Evaluate paired peaks in three NOAA water-level records."""

import argparse
import csv
import io
from pathlib import Path
from statistics import mean

SITES = ("8534720", "8536110", "8557380")
YEARS = range(2013, 2026)
DAY = 240
SLOTS = DAY * 30
ROOT = Path(__file__).parent


def read_levels():
    with (ROOT / "levels.csv").open(newline="", encoding="utf-8") as source:
        rows = csv.reader(source)
        if next(rows) != ["year", "slot", *SITES]:
            raise ValueError("Unexpected station order")
        for year in YEARS:
            stations = [[], [], []]
            for slot in range(SLOTS):
                y, t, *values = next(rows)
                if (int(y), int(t)) != (year, slot):
                    raise ValueError(f"Unexpected time at {year}, slot {slot}")
                for site, value in zip(stations, values, strict=True):
                    site.append(int(value) if value else None)
            yield year, stations
        if next(rows, None) is not None:
            raise ValueError("Unexpected trailing data")


def deviations(levels):
    result = [None] * len(levels)
    for t in range(3, len(levels) - 3):
        left, mid, right = levels[t - 3], levels[t], levels[t + 3]
        if None not in (left, mid, right):
            result[t] = abs(mid - (left + right) / 2)
    return result


def nearby(series, t):
    # Wrap only for whole-day shifts near the June boundaries.
    times = (i % len(series) for i in range(t - 10, t + 11))
    return max((i for i in times if series[i] is not None), key=series.__getitem__, default=None)


def ranked_days(first, second, paired=False):
    best = {}
    for t in range(13, SLOTS - 13):
        if first[t] is None:
            continue
        other = nearby(second, t)
        if other is None:
            continue
        score = min(first[t], second[other]) if paired else first[t]
        day = t // DAY
        if day not in best or score > best[day][0]:
            best[day] = score, t, other
    return sorted(best.values(), key=lambda row: -row[0])


def stamp(year, slot):
    day, tick = divmod(slot, DAY)
    hour, minute = divmod(tick * 6, 60)
    return f"{year}-06-{day + 1:02} {hour:02}:{minute:02}"


def evaluate():
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["method", "rank", "score_mm", "atlantic_utc", "atlantic_mm",
                     "cape_utc", "cape_mm", "lewes_utc", "lewes_mm"])
    shifts = [[] for _ in range(30)]
    pilot = []
    replication = {"atlantic": [], "cape": [], "pair": []}
    for year, levels in read_levels():
        atlantic, cape, lewes = map(deviations, levels)
        methods = {
            "atlantic": ranked_days(atlantic, cape),
            "pair": ranked_days(atlantic, cape, paired=True),
        }
        if 2014 <= year <= 2019:
            methods["cape"] = ranked_days(cape, atlantic)
        for method, ranked in methods.items():
            if not ranked:
                raise ValueError(f"No comparable days in June {year}")
            for rank, (score, t, other) in enumerate(ranked, 1):
                a, c = (other, t) if method == "cape" else (t, other)
                check = nearby(lewes, t)
                held = ("", "") if check is None else (stamp(year, check), lewes[check])
                writer.writerow([method, rank, score, stamp(year, a), atlantic[a],
                                 stamp(year, c), cape[c], *held])
            score, t, _ = ranked[0]
            check = nearby(lewes, t)
            if check is None:
                raise ValueError(f"Missing selected Lewes window in June {year}")
            print(method, stamp(year, t), score, "mm, Lewes", lewes[check], "mm,", len(ranked), "days")
            if year == 2013:
                continue
            if year < 2020:
                replication[method].append(lewes[check])
            elif method == "atlantic":
                pilot.append(lewes[check])
            else:
                for days, sample in enumerate(shifts):
                    index = nearby(lewes, (t + days * DAY) % SLOTS)
                    if index is None:
                        raise ValueError(f"Missing Lewes window in June {year} at shift {days}")
                    sample.append(lewes[index])

    paired = mean(shifts[0])
    placebo = max(map(mean, shifts[1:]))
    print(f"Pilot Lewes mean (mm) for pair {paired:.2f}, Atlantic {mean(pilot):.2f}, "
          f"strongest shift {placebo:.2f}")
    print("Pilot mean criterion met" if paired > max(mean(pilot), placebo)
          else "Pilot mean criterion missed")
    pair = replication["pair"]
    print(f"Replication Lewes mean (mm) for pair {mean(pair):.2f}")
    for method in ("atlantic", "cape"):
        control = replication[method]
        wins = sum(a > b for a, b in zip(pair, control, strict=True))
        decision = "passed" if wins >= 4 and mean(pair) > mean(control) else "failed"
        print(f"Against {method} ({mean(control):.2f} mm), {wins} strict wins, {decision}")
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    results = evaluate()
    target = ROOT / "daily.csv"
    if args.check:
        if target.read_text(encoding="utf-8") != results:
            raise SystemExit("Daily selections differ from the saved run")
    else:
        target.write_text(results, encoding="utf-8")
