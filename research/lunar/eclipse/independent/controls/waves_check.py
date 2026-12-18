"""Recalculate the eclipse comparisons from aggregate Apollo measurements."""

import csv
from collections import defaultdict
from datetime import datetime, timedelta
from math import expm1, log, sqrt
from pathlib import Path
from statistics import correlation, mean

ECLIPSES = ("1976-11-06", "1977-04-04")
PAIRS = {"12", "13", "14", "23", "24", "34"}


def rows(name):
    with Path(__file__).with_name(f"wave_{name}.csv").open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def delay():
    lags = rows("lags")
    assert len({r["seconds"] for r in lags}) == len(lags) == 118
    assert all(1.15 <= abs(float(r["seconds"])) <= 1.65 for r in lags)
    positive = [r for r in lags if float(r["seconds"]) > 0]
    for date, expected in zip(ECLIPSES, (34.7, 26.4)):
        inside, outside = (sqrt(mean(float(r[f"{date}_{part}"]) ** 2 for r in lags))
                           for part in ("inner", "outer"))
        peak = max(positive, key=lambda r: float(r[f"{date}_inner"]))
        change = 100 * (inside / outside - 1)
        assert round(change, 1) == expected and float(peak["seconds"]) == 1.3855
        print(f"{date} G3–G4 delayed match {change:+.1f}%, peak at {peak['seconds']} s")


def geometry():
    records = rows("pairs")
    assert len(records) == 72
    results = {}
    for screen, targets in (("none", (0.00230, 0.00210, 0.00089)),
                            ("all", (0.00213, 0.00269, 0.00081))):
        pairs = defaultdict(dict)
        for row in records:
            if row["screen"] == screen:
                pairs[row["moon"]][row["pair"]] = float(row["predicted"]) - float(row["swapped"])
        assert len(pairs) == 6 and all(set(values) == PAIRS for values in pairs.values())
        scores = {date: mean(values.values()) for date, values in pairs.items()}
        best_other = max(v for date, v in scores.items() if date not in ECLIPSES)
        values = [scores[date] for date in ECLIPSES] + [best_other]
        assert tuple(round(v, 5) for v in values) == targets
        assert min(values[:2]) > best_other
        print(f"Event mask {screen}, November, April and best ordinary date:", *map("{:.5f}".format, values))
        results[screen] = scores
        if screen == "none":
            for sensor in "1234":
                reduced = {d: mean(v for pair, v in p.items() if sensor not in pair)
                           for d, p in pairs.items()}
                leaders = sorted(reduced, key=reduced.get, reverse=True)[:2]
                assert (set(leaders) == set(ECLIPSES)) == (sensor in "12")
    return results["none"]


def adjacent_days(scores):
    records = rows("days")
    assert len(records) == 12
    expected = {
        ("1976-11-06", "all"): (-0.00064, 0.00230, 0.00127),
        ("1977-04-04", "all"): (0.00140, 0.00210, -0.00040),
        ("1976-11-06", "cut"): (-0.00087, 0.00188, 0.00148),
        ("1977-04-04", "cut"): (0.00122, 0.00260, -0.00055),
    }
    for (moon, sample), targets in expected.items():
        group = {int(r["days"]): r for r in records if r["moon"] == moon and r["sample"] == sample}
        assert set(group) == {-1, 0, 1}
        center = datetime.fromisoformat(group[0]["center"])
        assert center.date().isoformat() == moon
        for day, r in group.items():
            assert datetime.fromisoformat(r["center"]) == center + timedelta(days=day)
            assert int(r["retained"]) == min(int(r["inner"]), int(r["outer"]))
        for metric in ("g3", "mean_change"):
            assert float(group[0][metric]) > max(float(group[i][metric]) for i in (-1, 1))
        if sample == "all":
            assert abs(float(group[0]["g3"]) - scores[moon]) < 1e-8
            assert int(group[0]["retained"]) == 704
        spacing = tuple(round(float(group[i]["g3"]), 5) for i in (-1, 0, 1))
        assert spacing == targets
        print(moon, sample, "spacing scores", *spacing)


def speeds():
    scan = rows("speeds")
    assert [float(r["mps"]) for r in scan] == [25 + i / 2 for i in range(91)]
    for date, expected in zip(ECLIPSES, ((40.5, 39, 57), (39.5, 39.5, 26))):
        peaks = [max(scan, key=lambda r: float(r[date + suffix])) for suffix in ("", "_mask", "_shift")]
        assert tuple(float(r["mps"]) for r in peaks) == expected
        assert float(peaks[0][date]) > float(peaks[2][date + "_shift"])
        print(date, "peak speeds in m/s, full, masked, shifted", *(r["mps"] for r in peaks))
    september = max(scan, key=lambda r: float(r["1976-09-08"]))
    assert float(september["mps"]) == 40.5


def thermal():
    phases = rows("thermal")
    nights = [r for r in phases if r["midnight"]]
    assert sum(int(r["rock"]) for r in phases) == 45
    assert sum(int(r["module"]) + int(r["other"]) for r in phases) == 8101 - 45
    assert sum(int(r["rock"]) for r in nights) == 2
    assert sum(int(r["shared_hours"]) for r in nights) == 40
    assert sum(int(r["shared_rock"]) for r in nights) == 0
    before, after, hadley = [], [], []
    for i, row in enumerate(phases):
        if not row["midnight"] or i < 2 or i + 2 >= len(phases):
            continue
        if any(p["complete"] != "1" for p in phases[i - 2:i + 3]):
            continue
        for rates, phase in ((before, phases[i - 1]), (after, phases[i + 2])):
            assert phase["phase"].startswith("sunset")
            rates.append(int(phase["rock"]) / float(phase["hours"]))
        hadley.append(log(float(row["hadley"])))
    assert len(hadley) == 7
    correlations = [correlation(rates, hadley) for rates in (before, after)]
    assert [round(r, 2) for r in correlations] == [0.04, 0.65]
    print("Boulder candidates, preceding and following late daylight", *map("{:+.2f}".format, correlations))


def bands():
    windows = defaultdict(dict)
    for r in rows("bands"):
        if int(r["blocks"]) >= 180:
            windows[r["date"], int(r["side"])][r["phase"]] = log(float(r["mid"]) / float(r["high"]))
    groups = defaultdict(list)
    for (date, side), event in windows.items():
        required = {"ingress", "egress", "before", "after"}
        if side or not required.issubset(event):
            continue
        controls = [windows.get((date, offset), {}) for offset in (-1, 1)]
        controls = [r for r in controls if r.keys() == event.keys()]
        assert len(controls) == (1 if date == "1977-04-04" else 2)
        delta = {k: event[k] - mean(r[k] for r in controls) for k in event}
        outside = (delta["before"] + delta["after"]) / 2
        edges = (delta["ingress"] + delta["egress"]) / 2 - outside
        if "peak" in event:
            groups["complete edges"].append(edges)
            groups["complete center"].append(delta["peak"] - outside)
        else:
            groups["partial edges"].append(edges)
    expected = {"complete edges": (4, 5, 45.0), "complete center": (5, 5, 197.1),
                "partial edges": (0, 3, -14.2)}
    for label, target in expected.items():
        values = groups[label]
        change = 100 * expm1(mean(values))
        positive = sum(v > 0 for v in values)
        assert (positive, len(values), round(change, 1)) == target
        print(f"Apollo 15 {label}, {positive}/{len(values)} increases, {change:+.1f}%")


if __name__ == "__main__":
    delay()
    adjacent_days(geometry())
    speeds()
    thermal()
    bands()
