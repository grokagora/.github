"""Recalculate the Apollo 15 forecast, calibration and simulated soil comparisons offline."""

import csv
from collections import defaultdict
from datetime import datetime, timedelta
from math import cos, expm1, fsum, log, sin, sqrt, tau
from pathlib import Path
from statistics import mean

HERE = Path(__file__).parent
MODELS = ("flat", "annual", "lunar12", "sidereal")


def rows(name):
    with (HERE / name).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def forecast():
    nights = defaultdict(dict)
    selected = set()
    for row in rows("night_forecasts.csv"):
        date, offset = row["midnight"], int(row["hours"])
        assert datetime.fromisoformat(date) + timedelta(hours=offset) == datetime.fromisoformat(row["center"])
        assert offset not in nights[date]
        assert bool(row["measured"]) == (int(row["blocks_used"]) >= 180)
        nights[date][offset] = row
        if row["selected_night"] == "1":
            selected.add(date)

    assert len(nights) == 34
    scores = {}
    available = used = 0
    for date, data in nights.items():
        assert set(data) == {-60, -36, -18, 18, 36, 60}
        sides = [[r for h, r in data.items() if sign * h > 0 and r["measured"]] for sign in (-1, 1)]
        available += sum(map(len, sides))
        if min(map(len, sides)) < 2:
            continue
        used += sum(map(len, sides))
        scores[date] = {
            model: mean(
                mean(log(float(r["measured"]) / float(r[model])) ** 2 for r in side)
                for side in sides
            )
            for model in MODELS
        }

    assert (available, used, len(scores)) == (185, 175, 31)
    error = {key: sqrt(mean(row[key] for row in scores.values())) for key in MODELS}
    assert [round(error[k], 5) for k in MODELS] == [0.07541, 0.06868, 0.06962, 0.07025]
    assert round(100 * (1 - error["annual"] / error["flat"]), 1) == 8.9
    wins = {date for date, row in scores.items() if row["annual"] < row["flat"]}
    assert len(wins) == 21 and len(selected) == 13 and selected <= scores.keys()
    assert len(selected & wins) == 12 and len(wins - selected) == 9
    for rival in ("flat", "lunar12", "sidereal"):
        retained = sorted(scores.values(), key=lambda r: r[rival] - r["annual"])[:-2]
        ratio = sqrt(mean(r["annual"] for r in retained) / mean(r[rival] for r in retained))
        if rival == "flat":
            assert round(100 * (1 - ratio), 1) == 5.7
        else:
            assert ratio > 1
    print("Verified 204 forecasts, 175 scored hours, 21 wins in 31 nights and three sensitivity checks.")


def calibration():
    years = defaultdict(list)
    sample = rows("calibration_nights.csv")
    assert len({r["midnight"] for r in sample}) == len(sample) == 75
    assert sum(int(r["pairs"]) for r in sample) == 315
    for row in sample:
        years[row["midnight"][:4]].append(row)
    for field, expected in (("log_background", 28.6), ("log_step", -2.6)):
        cross = variance = 0
        for group in years.values():
            phase = mean(float(r["feb_cos"]) for r in group)
            for row in group:
                x = float(row["feb_cos"]) - phase
                cross += x * float(row[field])
                variance += x * x
        assert round(100 * expm1(2 * cross / variance), 1) == expected
    print("Verified the background and coil fits for 630 steps across 75 nights.")


def soil():
    records = rows("soil_midnights.csv")
    dates = [datetime.fromisoformat(r["midnight"]) for r in records]
    assert len(set(dates)) == len(dates) == 76 and dates == sorted(dates)
    split = sum(d.year < 1975 for d in dates)
    assert split == 42 and dates[-1].year == 1977
    years = [(d - dates[0]).total_seconds() / (86400 * 365.2422) for d in dates]

    # Fit each projection on the early nights only. Apply it unchanged to all dates.
    def dot(a, b):
        return fsum(x * y for x, y in zip(a[:split], b[:split]))

    def residual(values, basis):
        for term in basis:
            weight = dot(term, values) / dot(term, term)
            values = [y - weight * x for x, y in zip(term, values)]
        return values

    calendar = [[1] * len(dates), years, [sin(tau * t) for t in years], [cos(tau * t) for t in years]]
    basis = []
    for column in calendar:
        basis.append(residual(column, basis))
    baseline = residual([log(float(r["power_ratio"])) for r in records], basis)
    rmse = sqrt(mean(y * y for y in baseline[split:]))
    assert round(rmse, 5) == 0.18916
    for field, expected, reverse, increase, wins in (
        ("gradient_k_m", 0.25626, 0.19211, 35.5, 9),
        ("cooling_k", 0.21593, 0.19644, 14.2, 13),
    ):
        for key, target in ((field, expected), ("reverse_" + field, reverse)):
            term = residual([float(r[key]) for r in records], basis)
            errors = residual(baseline, [term])[split:]
            score = sqrt(mean(y * y for y in errors))
            assert round(score, 5) == target
            if key == field:
                assert round(100 * (score / rmse - 1), 1) == increase
                assert sum(abs(a) < abs(b) for a, b in zip(errors, baseline[split:])) == wins
    print("Verified the calendar and four soil fits on 42 early and 34 later midnights.")


if __name__ == "__main__":
    forecast()
    calibration()
    soil()
