"""Recount the published Apollo control comparisons without downloading tapes."""

import csv
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import median


def rows(name):
    with Path(__file__).with_name(name).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def sampling():
    windows = rows("transfer.csv")
    trials = rows("transfer_trials.csv")
    expected = {
        "S15": [(76, 73, 73), (76, 74, 74)],
        "S14": [(76, 71, 71), (76, 70, 70)],
        "S16": [(67, 66, 66), (67, 67, 66)],
    }
    for site, offsets in expected.items():
        for offset, counts in zip(("-1", "1"), offsets):
            group = [r for r in windows if (r["station"], r["offset_d"]) == (site, offset)]
            assert len({r["utc"] for r in group}) == len(group)
            valid = [r for r in group if int(r["blocks"]) >= 1080 and int(r["paired"]) > 0]
            wins = sum(float(r["spread50"]) < float(r["contiguous50"]) for r in valid)
            assert (len(group), len(valid), wins) == counts, (site, offset)
            assert 3 * wins >= 2 * len(valid)
            summary, = [r for r in trials if (r["station"], r["offset_d"], r["control"])
                        == (site, offset, "contiguous")]
            assert int(summary["spread_window_wins"]) == wins
            assert int(summary["windows"]) == len(valid)
            assert int(summary["pairs"]) == sum(int(r["paired"]) for r in valid)
            print(f"{site} day {int(offset):+d}: {wins}/{len(valid)} wins, {len(group)} requested")

    for control, totals in (("contiguous", (7603, 9543)), ("random", (5426, 9830)),
                            ("jitter", (4952, 9842))):
        group = [r for r in trials if r["station"] in ("S14", "S16")
                 and r["offset_d"] in ("-1", "1") and r["control"] == control]
        assert len(group) == len({(r["station"], r["offset_d"]) for r in group}) == 4
        wins, pairs = (sum(int(r[key]) for r in group) for key in ("spread_wins", "pairs"))
        assert (wins, pairs) == totals
        print(f"Apollo 14 and 16 vs {control}: {wins}/{pairs} ({wins / pairs:.1%})")


def daylight():
    data = rows("simultaneous.csv")
    visit = [r for r in data if r["event"] == "level"]
    assert all(r["receiver"] == "3" and r["utc"].startswith("1971-08-01") for r in visit)
    assert Counter(r["site"] for r in visit) == {"12": 33, "14": 34, "15": 33}
    channels = {(site, cell) for site in ("12", "14", "15") for cell in ("AX4", "AX5", "AX6")}
    center = {(site, cell): median(int(r["count"]) for r in visit
                                   if (r["site"], r["channel"]) == (site, cell))
              for site, cell in channels}
    outliers = [r for r in visit if abs(int(r["count"]) - center[r["site"], r["channel"]]) > 1]
    assert [(r["site"], r["channel"], r["count"]) for r in outliers] == [
        ("15", "AX5", "1"), ("15", "AX6", "0")]
    between = [r for r in visit if outliers[0]["utc"] < r["utc"] < outliers[1]["utc"]]
    reading, = between
    assert (reading["site"], reading["channel"], reading["utc"]) == (
        "14", "AX6", "1971-08-01T17:10:44.041")
    assert int(reading["count"]) == center["14", "AX6"] == 26
    for event, minimum, maximum in (("totality", 0, 3), ("sunlight", 15, 193)):
        group = [r for r in data if r["event"] == event]
        assert all(r["utc"].startswith("1971-08-06") for r in group)
        assert Counter((r["site"], r["channel"]) for r in group) == dict.fromkeys(channels, 11)
        values = [int(r["count"]) for r in group]
        assert (min(values), max(values)) == (minimum, maximum)
    print("Solar cells: 1, 26, 0 during the visit. All 99 eclipse readings were 0–3.")


def continuity():
    gaps = [r for r in rows("interruptions.csv") if float(r["separation_s"]) > 3]
    assert len(gaps) == 10 and sum(int(r["good_frames"]) <= 1 for r in gaps) == 9
    gap = max(gaps, key=lambda r: float(r["separation_s"]))
    assert round(float(gap["separation_s"]), 3) == 32.300
    frames = rows("continued.csv")
    assert len(frames) == int(gap["good_frames"]) == 53
    assert 2 * len(frames) == int(gap["missing"]) == 106
    assert [int(r["slot"]) for r in frames] == list(range(33, 86))
    assert all(r["receiver"] == "3" and gap["last_valid"] < r["utc"] < gap["next_valid"]
               for r in frames)
    times = [datetime.fromisoformat(r["utc"]) for r in frames]
    assert all((b - a).total_seconds() in (0.603, 0.604) for a, b in zip(times, times[1:]))
    print("The 32.300-second magnetic gap contains 53 consecutive station frames.")


def recovery():
    speech, = [r for r in rows("voice_ranks.csv")
               if (r["metric"], r["seconds"], r["rule"]) == ("SP", "10", "all")]
    assert (int(speech["counts"]), int(speech["others"])) == (12, 71)
    limits = {r["rule"]: r for r in rows("limits.csv")}
    assert all(int(limits[rule]["above_other_median"]) == 12 for rule in ("all", "no_limits"))
    assert [int(limits[k]["rank_094744"]) for k in ("all", "no_limits")] == [1, 5]
    camera = {r["state"]: r for r in rows("pan_scores.csv")
              if (r["width"], r["offset_s"], r["shift_s"]) == ("10", "0", "0")}
    for key in ("counts", "others"):
        assert sum(int(camera[k][key]) for k in ("still", "moving", "unknown")) == int(speech[key])
    still = camera["still"]
    assert (int(still["counts"]), int(still["others"]), float(still["fraction"])) == (2, 14, 1)
    print("Core recovery: 12 counts above the other 71 turns’ median. Two passed the no-pan screen.")


if __name__ == "__main__":
    sampling()
    daylight()
    continuity()
    recovery()
