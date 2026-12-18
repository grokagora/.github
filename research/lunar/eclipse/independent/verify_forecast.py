"""Recount the public Apollo comparisons without retrieving the source tapes."""

import csv
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent
PANEL = ROOT / "panel"


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def locations():
    fits = rows(PANEL / "edges.csv")
    pairs = {}
    for row in fits:
        key = (row["site"], tuple(row["dates"].split()))
        pairs.setdefault(key, {})[row["method"]] = float(row["km"])
    assert len(fits) == 44 and len(pairs) == 22
    triples = [pair for (_, dates), pair in pairs.items() if len(dates) == 3]
    full = {site: pair for (site, dates), pair in pairs.items() if len(dates) == 5}
    assert full == {"12": {"center": 72.73, "entrance": 46.28},
                    "15": {"center": 76.54, "entrance": 39.59}}
    assert len(triples) == 20
    assert sum(p["entrance"] < p["center"] for p in triples) == 18


def forecasts():
    predictions = rows(PANEL / "predictions.csv")
    scores = rows(PANEL / "scores.csv")
    assert len(scores) == len(predictions) == 10
    assert len({(p["date"], p["site"]) for p in predictions}) == 10
    assert len({p["date"] for p in predictions}) == 6
    eligible = []
    for p, s in zip(predictions, scores, strict=True):
        assert (p["date"], p["site"]) == (s["date"], s["site"])
        if p["site"] not in ("12", "15") or float(p["coverage"]) < 0.5:
            assert not s["entrance_error_s"] and not s["center_error_s"]
            continue
        eligible.append(s)
        for method in ("center", "entrance"):
            error = float(s["observed_s"]) - float(p[f"{method}_pred_s"])
            assert abs(error - float(s[f"{method}_error_s"])) <= 0.011
    assert len(eligible) == 5
    for method, expected in (("center", (358, 658, 1)), ("entrance", (153, 225, 2)),
                             ("reference", (124, 285, 2))):
        errors = [abs(float(s[f"{method}_error_s"])) for s in eligible]
        assert (round(mean(errors)), round(max(errors)), sum(e <= 120 for e in errors)) == expected
    for method, expected in (("mirror", 38.3), ("quadratic", 40.0)):
        assert round(mean(abs(float(s[f"{method}_error_s"])) for s in scores), 1) == expected


def instruments():
    archive = PANEL / "archive"
    levels = {r["cell"]: int(r["shift_s"]) for r in rows(archive / "levels.csv")
              if r["date"] == "1977-04-04" and r["site"] == "15"}
    assert levels["AX4"] - levels["AX5"] == 59
    models = {}
    for row in rows(archive / "model.csv"):
        key = (row["calibrated"], row["site"], row["date"], row["samples"])
        models.setdefault(key, {})[row["model"]] = float(row["rms_pp"])
    calibrated = [p for k, p in models.items() if k[0] == "1"]
    raw = [p for k, p in models.items() if k[0] == "0"]
    assert len(raw) == len(calibrated) == 10
    assert sum(p["memory"] < p["shift"] for p in raw) == 7
    assert sum(p["memory"] < p["shift"] for p in calibrated) == 10
    assert sum(p["memory"] < p["shift_power"] for p in calibrated) == 9
    for model, expected in (("memory", 1.319), ("shift", 3.785), ("shift_power", 1.621)):
        assert round(median(p[model] for p in calibrated), 3) == expected
    nights = rows(archive / "path/night/receiver_scores.csv")
    best = next(row for row in nights if row["test"] == "dominant_30")
    assert int(best["dates"]) == 76 and round(float(best["within_id_pct"]), 1) == 8.6


def catalog():
    folder = ROOT.parents[1] / "replication/five/calendar/triples"
    windows = rows(folder / "triples.csv")
    gaps = rows(folder / "gaps.csv")
    assert len(windows) == len(gaps) == 44
    assert [r["utc14"] for r in windows] == [r["start14"] for r in gaps]
    assert all(r["utc15"][:10] != r["doy_date15"] for r in windows)
    assert sum("0" in (r["type14"], r["type16"]) for r in windows) == 41
    assert sum(int(r["longest_s"]) >= 5 for r in gaps) == 42
    assert sum(int(r["longest_s"]) >= 180 for r in gaps) == 30


if __name__ == "__main__":
    locations()
    forecasts()
    instruments()
    catalog()
    print("Verified Apollo fits, forecasts, instrument comparisons and shared gaps")
