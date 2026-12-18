"""Recount the published Apollo control comparisons without downloading tapes."""

import csv
from collections import Counter
from cmath import phase, rect
from datetime import datetime, timedelta
from itertools import product
from math import expm1, log, tau
from pathlib import Path
from statistics import linear_regression, median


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


def drill_position():
    readings = rows("borehole.csv")
    assert len(readings) == 6
    solar = {(r["utc"], r["channel"], r["count"]) for r in rows("simultaneous.csv")
             if r["event"] == "level" and r["site"] == "15" and int(r["count"]) <= 1}
    assert {(r["utc"], r["cell"], r["count"]) for r in readings} == solar
    assert Counter(r["layout"] for r in readings) == {"report": 2, "map": 2, "adverse": 2}
    for r in readings:
        assert 22 + 5 <= float(r["clip_s"]) <= 43 - 5
        assert 90 < float(r["min_az_deg"]) < float(r["az_deg"]) < 180
        assert float(r["north_m"]) - 1 > 2.94
    print("Both low readings fall inside the drill shot even with a five-second shift.")


def power_cycle():
    nights = rows("shunt.csv")
    assert len({r["utc"] for r in nights}) == len(nights) == 76
    early = [r for r in nights if r["utc"] < "1977-03-12"]
    late = [r for r in nights if r["utc"] >= "1977-03-12"]
    assert (len(early), len(late)) == (69, 7)
    assert all(464.5 <= float(r["peak_s"]) <= 494 for r in early)
    for group, limits in ((early, (7.46, 9.75)), (late, (0.10, 0.23))):
        amplitudes = [float(r["amplitude"]) for r in group]
        assert (round(min(amplitudes), 2), round(max(amplitudes), 2)) == limits

    for state, expected in (("high", 9.2), ("low", 9.7), ("tight_high", 8.9), ("tight_low", 9.8)):
        prefix = "tight_" if state.startswith("tight_") else ""
        matched = [r for r in nights if min(int(r[prefix + "high_n"]), int(r[prefix + "low_n"])) >= 20]
        assert matched == early
        x = [float(r["feb_cos"]) for r in matched]
        y = [log(float(r[state])) for r in matched]
        contrast = 100 * expm1(2 * linear_regression(x, y).slope)
        assert round(contrast, 1) == expected
        print(f"February relative to August, {state}: {contrast:+.1f}% on {len(matched)} nights")

    readings = rows("side.csv")
    assert len(readings) == 18
    first = [datetime.fromisoformat(r["utc"]) for r in readings if r["window"] == "midnight"]
    extra = [r for r in readings if r["window"] == "previous_day"]
    assert len(first) == 12 and len(extra) == 6
    assert [datetime.fromisoformat(r["utc"]) + timedelta(days=1) for r in extra] == first[::2]
    for r in readings:
        other = max(float(r[f"temp{i}"]) for i in (1, 2, 3, 5, 6))
        assert float(r["temp4"]) > other
        if r["window"] == "previous_day":
            assert other < 0.057 and 0.589 <= float(r["temp4"]) < 0.654
            assert float(r["ae5_iqr"]) in (14, 15)
    delays = [float(r["temp4_lag_s"]) for r in extra]
    assert (min(delays), max(delays)) == (11.25, 20.34)

    cycle = rows("side_cycle.csv")
    assert len(cycle) == 24
    # Compare first harmonics of the averaged channels, separate from the per-tape fits.
    weights = [rect(1, tau * float(r["phase"])) for r in cycle]
    shunt, temperature = (sum(w * float(r[key]) for w, r in zip(weights, cycle))
                          for key in ("ae5", "temp4"))
    period = median(float(r["period_s"]) for r in extra)
    delay = phase(temperature / shunt) * period / tau
    assert round(delay, 1) == 15.7
    print(f"Channel 4 has the largest amplitude on all six additional recordings. Mean curve delay ≈ {delay:.1f} s.")

    tests = rows("side_power.csv")
    changes = []
    for r in tests:
        level = median([float(r["ae5_a"]), float(r["ae5_b"])])
        watts = float(r["reserve_drop_w"])
        if not watts:
            assert level - float(r["baseline"]) == 1.5
            continue
        for key in ("baseline", "local_baseline"):
            changes.append(4 * (level - float(r[key])) / watts)
    assert len(changes) == 6 and (round(min(changes), 1), round(max(changes), 1)) == (14.3, 15.8)
    operating, standby, off = rows("side_cutoff.csv")
    assert float(operating["p95"]) - float(operating["p05"]) == 3
    assert standby["first_counter"] == off["nonzero"] == "0" and int(off["side_n"]) == 1490


def extraction_tests():
    later, = [r for r in rows("edges.csv") if (r["job"], r["width"], r["trim"], r["shift"])
              == ("full", "10", "0", "0")]
    assert (int(later["windows"]), int(later["above"])) == (3694, 6)
    earlier, = [r for r in rows("between.csv") if (r["width"], r["trim"], r["begin_utc"])
                == ("10", "0", "09:41:07")]
    assert round(float(earlier["max_clear"]), 2) == 94.89
    assert round(float(later["max_sp"]), 2) == 91.62
    peaks = [r for r in rows("flex_trend.csv") if r["metric"] == "peak"]
    variants = {(int(r["trim"]), int(r["width"]), int(r["shift"])) for r in peaks}
    assert len(peaks) == 28 and variants == set(product((0, 1), (5, 10), range(-3, 4)))
    main, = [r for r in peaks if (r["trim"], r["width"], r["shift"]) == ("1", "10", "0")]
    assert (float(main["first5"]), float(main["final7"])) == (5.0, 5.4)
    assert not any(float(r["final7"]) < float(r["first5"]) and
                   max(float(r["rho12"]), float(r["rho7"])) <= -0.7 for r in peaks)
    print("Six counting windows above the later maximum. No variant met the falling-pitch rule.")


if __name__ == "__main__":
    sampling()
    daylight()
    continuity()
    recovery()
    drill_position()
    power_cycle()
    extraction_tests()
