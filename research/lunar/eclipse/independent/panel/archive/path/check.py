"""Check the principal comparisons from the archived excerpts without network access."""

import csv
import gzip
from datetime import datetime
from itertools import pairwise
from math import cos, hypot, isclose, log, pi
from pathlib import Path
from statistics import correlation, median

HERE = Path(__file__).parent


def rows(name):
    with (HERE / name).open() as fp:
        return list(csv.DictReader(fp))


def utc(row):
    return datetime.fromisoformat(row["utc"])


def check_visit():
    vectors = rows("magnetic.csv")
    samples = [
        (hypot(*[float(r[k]) for k in ("x_nt", "y_nt", "z_nt")]), utc(r)) for r in vectors if r["x_nt"]
    ]
    peak, t = max(samples)
    day = rows("windows.csv")[0]
    assert round(peak, 4) == float(day["peak_nt"]) and t == datetime.fromisoformat(day["peak_utc"])
    assert len([r for r in vectors if not r["x_nt"] and utc(r) < t]) == 106
    light = rows("../traverse/hadley.csv")
    dark = [r for r in light if r["cell"] and int(r["count"]) <= 1]
    assert [(r["cell"], r["count"]) for r in dark] == [("AX5", "1"), ("AX6", "0")]
    command = max(utc(r) for r in light if r["accepted_octal"] == "123" and utc(r) < utc(dark[0]))
    assert (command - t).total_seconds() == 5.434
    assert (utc(dark[0]) - t).total_seconds() == 72.449
    radio = datetime(1971, 8, 1, 17, 10, 43)
    assert utc(dark[0]) < radio < utc(dark[1])
    assert round(max(x for x, s in samples if abs((s - radio).total_seconds()) <= 30), 2) == 11.48
    orbit = [float(r["b_nt"]) for r in rows("orbit.csv")]
    assert (len(orbit), median(orbit), max(orbit)) == (36, 4.9, 8.5)


def check_controls():
    for table, n, expected in [
        ("daylight.csv", 70, [288951, 16, 9, 2]),
        ("repeat.csv", 24, [112360, 1, 0, 0]),
    ]:
        data = rows(table)
        assert len(data) == n
        assert [
            sum(int(r[k]) for r in data) for k in ("supported", "low", "paired", "episodes")
        ] == expected
    fresh = {Path(r["file"]).name for r in rows("fresh.csv")}
    assert fresh == {r["tape"] for r in rows("repeat.csv") if int(r["supported"]) >= 2000}
    assert fresh.isdisjoint(r["tape"] for r in rows("daylight.csv"))
    assert {r["tape"] for r in rows("pairs.csv")} == {"pse.a14.1.1", "pse.a15.1.1"}
    assert not rows("matches.csv")
    for band, count in [("all", 18849), ("240-253", 1209)]:
        data = [
            r for r in rows("plate.csv") if r["start_band"] == band and Path(r["file"]).name in fresh
        ]
        assert len(data) == 12 and sum(int(r["pairs"]) for r in data) == count
        assert all(r["gt1"] == "0" for r in data)
    assert [int(r["middle"]) - int(r["previous"]) for r in rows("jumps.csv")] == [3, 7, 4]


def check_forecast():
    dates = rows("night/midnights.csv")[42:]
    predictions = rows("night/forecast_nights.csv")
    assert len(predictions) == len(dates) == 34
    assert [(r["utc"], float(r["observed"])) for r in predictions] == [
        (r["utc"], float(r["median_rms"])) for r in dates
    ]
    fits = {r["model"]: r for r in rows("night/forecast.csv")}
    for name, result in fits.items():
        errors = [abs(float(r[name]) - float(r["observed"])) for r in predictions]
        assert isclose(sum(errors) / 34, float(result["mae"]), abs_tol=1e-8)
        assert isclose((sum(e**2 for e in errors) / 34) ** 0.5, float(result["rmse"]), abs_tol=1e-8)
    assert round(100 * (1 - float(fits["year"]["rmse"]) / float(fits["mean"]["rmse"]))) == 25
    assert float(fits["year"]["mae"]) > float(fits["12_months"]["mae"])
    paired = {
        r["model"]: r for r in rows("night/alias.csv") if r["metric"] == "p50" and r["flank_days"] == "2"
    }
    assert all(r["test"] == "30" for r in paired.values())
    assert [round(float(paired[k]["error_rms"]), 5) for k in ("year", "sidereal", "reverse")] == [
        0.02906,
        0.04941,
        0.03598,
    ]


def check_annual_controls():
    pairs = [
        r
        for r in rows("night/offset_pairs.csv")
        if (r["stage"], r["baseline"], r["width"], r["offset_d"]) == ("local", "odd", "0.1", "0")
    ]
    assert len({r[k] for r in pairs for k in ("high", "low")}) == 16
    assert len(pairs) == 8 and all(
        abs(float(r["code_high"]) - float(r["code_low"])) <= 0.1 for r in pairs
    )
    pct = [100 * (float(r["rms_high"]) / float(r["rms_low"]) - 1) for r in pairs]
    assert min(pct) > 0 and round(median(pct), 2) == 6.94
    fit = next(
        r
        for r in rows("night/illumination_fit.csv")
        if (r["station"], r["driver"], r["period"]) == ("S15", "shadow", "before")
    )
    assert fit["nights"] == "76" and fit["eclipses"] == "13"
    assert round(float(fit["raw_r"]), 3) == 0.614 and round(float(fit["residual_r"]), 3) == 0.077
    power = rows("night/power_ratio.csv")
    assert len(power) == 12 and all(float(r["mid_pct"]) > float(r["high_pct"]) for r in power)
    assert len(rows("night/power_dates.csv")) == 3 * 76


def check_night_timing():
    medians = [r for r in rows("night/clock_merge.csv") if r["metric"] == "p50" and r["kind"] == "all"]
    assert [(int(r["n"]), int(r["strictly_descending"])) for r in medians] == [
        (74, 74),
        (74, 74),
        (71, 63),
    ]
    assert float(medians[0]["min_early"]) > 0.60 > float(medians[0]["max_late"])
    data = rows("night/dial.csv")
    assert len(data) == 12 * 76 * 3
    for r in data:
        assert bool(r["score"]) == (int(r["blocks"]) >= (180 if r["method"] == "hour" else 30))
        if r["score"]:
            assert (float(r["score"]) > 0.60) == (r["label"] == "early")
            assert (r["label"] == "early") == ((float(r["offset"]) < 0) == bool(int(r["correct"])))
    test = [r for r in data if abs(float(r["offset"])) == 3.5 and r["score"]]
    hour, middle, spread = [
        {r["center"]: int(r["correct"]) for r in test if r["method"] == method}
        for method in ("hour", "middle", "spread")
    ]
    assert len(hour) == 144 and sum(hour.values()) == 142
    common = middle.keys() & spread.keys()
    assert len(common) == 143 and all(spread[k] >= middle[k] for k in common)
    assert [sum(scores[k] for k in common) for scores in (middle, spread)] == [130, 140]
    minutes = rows("night/minute.csv")
    assert len(minutes) == 152 * 7
    primary = [r for r in minutes if r["method"] == "spread" and r["score"]]
    assert len(primary) == 96 and all(r["correct"] == "1" for r in primary)
    assert len({r["midnight"] for r in primary}) == 68
    scores = {
        (r["group"], r["method"]): (int(r["n"]), int(r["right"]))
        for r in rows("night/minute_scores.csv")
        if r["offset"] == "pooled"
    }
    assert scores["matched", "continuous"] == (96, 86)
    assert scores["both60", "spread"] == (0, 0)
    assert scores["both60", "spread38"] == (120, 119)
    assert scores["both60", "continuous38"] == (120, 97)
    early, late, pooled = rows("night/minute_forecast.csv")
    assert all(float(r["annual_log_rmse"]) < float(r["mean_log_rmse"]) for r in [early, late, pooled])
    assert float(early["lunar12_log_rmse"]) < float(early["annual_log_rmse"])
    assert int(pooled["test"]) == 65
    clock = rows("night/clock_residual.csv")[0]
    assert round(float(clock["at30_r"]), 3) == -0.970 and round(float(clock["clean_r"]), 3) == 0.028
    shape = rows("night/season_shape_fit.csv")[1]
    assert shape["period"] == "later" and shape["positive"] == "9"
    assert rows("night/rounds_ratio.csv")[1]["n"] == "49"
    assert rows("night/cooling_share.csv")[0]["tc_ahead"] == "32"
    assert sum(float(r["feb_pct"]) > 0 for r in rows("night/dial_clean.csv")) == 12


def check_stress():
    def records(key, **match):
        return [r for r in rows(f"night/{key}.csv") if all(r[k] == v for k, v in match.items())]

    events = records("stress_events")
    assert len(events) == 417 and len({r["start"] for r in events}) == 417
    for kind, n in (("5", 114), ("1", 113), ("2", 117)):
        assert sum(r["type"] == kind and bool(r["hz30"]) for r in events) == n
        (fit,) = records("stress_fits", period="late", source=kind, method="mean", summary="fit")
        (hi,) = records("stress_fits", period="late", source=kind, method="mean", summary="hi")
        assert 7 < float(fit["expected8"]) / float(fit["observed8"]) < 9 and float(hi["residual8"]) < 0
    assert len(records("stress_nights")) == 68
    (weak,) = records("stress_weak", type="5", group="middle", summary="lo")
    assert float(weak["mid"]) > 0 and float(weak["excess_product"]) > 0
    (rate,) = records("stress_rate", exposure="adjusted", period="all", group="5")
    assert (rate["pre_n"], rate["post_n"], rate["matched"]) == ("182", "83", "68")
    assert -0.11 < float(rate["pre_r"]) < -0.10
    for sample, sign in (("between", 1), ("matched", -1)):
        (mirrored,) = records("mirror", sample=sample, metric="mid", kept_pct="100")
        assert mirrored["nights"] == "30" and sign * float(mirrored["relative_pct"]) > 0
    (eclipse,) = records(
        "shadow_summary", eclipse="complete", screen="all", phase="peak", fit="matched", band="ratio"
    )
    assert eclipse["positive"] == eclipse["dates"] == "5" and 197 < float(eclipse["pct"]) < 198
    dates = {"1976-11-06", "1977-04-04"}
    for kind in ("none", "module", "all"):
        trial = records("shadow_speed", screen=kind)
        assert len(trial) == 6
        top = sorted(trial, key=lambda r: float(r["difference"]), reverse=True)[:2]
        assert {r["moon"] for r in top} == dates
        for r in top:
            assert 39 <= float(r["best_mps"]) <= 41
            pairs = records("shadow_speed_pairs", moon=r["moon"], screen=kind)
            score = sum(float(p["predicted"]) - float(p["swapped"]) for p in pairs) / 6
            assert len(pairs) == 6 and isclose(score, float(r["difference"]), abs_tol=2e-8)
    for date in dates:
        for sample in ("all", "cut"):
            controls = records("shadow_days", moon=date, sample=sample)
            assert len(controls) == 3
            for key in ("g3", "mean_change"):
                assert max(controls, key=lambda r: float(r[key]))["days"] == "0"

    for group, rank in (("short", "1"), ("long", "6")):
        (subset,) = records("shadow_subset", screen="all", moon="1976-11-06", group=group)
        assert subset["rank"] == rank

    phases = records("thermal_source_phases")
    assert sum(int(r["rock"]) for r in phases) == 45
    assert sum(int(r["rock"]) for r in phases if r["phase"].startswith("night")) == 2
    for k in ("TG11", "TG22"):
        (test,) = records(
            "gradient_scores", bridge=k, sample="main", band="ratio", predictor="prior_change"
        )
        assert abs(float(test["r"])) < 0.04 and float(test["reduction_pct"]) < 0
    for term in ("gradient", "cooling"):
        (model,) = records(
            "shallow_fits", minutes="30", direction="prior", outcome="ratio", term=term, mode="add"
        )
        assert float(model["model_rmse"]) > float(model["calendar_rmse"])
    for r in records("tilt_scores", sample="far12"):
        if r["measure"] in ("x", "y"):
            assert r["nights"] == "52" and abs(float(r["ratio_r"])) < 0.05


def check_ground():
    def records(key, **match):
        return [r for r in rows(f"night/{key}.csv") if all(r[k] == v for k, v in match.items())]

    pairs = records("coil_steps", status="ok")
    assert len(pairs) == 315 and len(records("coil_candidates")) == 327
    assert all(float(r["peak1"]) * float(r["peak2"]) < 0 for r in pairs)
    (coil,) = records("coil_scores", sample="main")
    assert int(coil["nights"]) == 75 and float(coil["coil_hi"]) < float(coil["ambient_lo"])
    neighbors = records("coil_neighbors")
    assert [r["first"] for r in neighbors] == [r["first"] for r in pairs]
    assert sum(min(int(r["n_pre"]), int(r["n_post"])) >= 30 for r in neighbors) == 312
    fits = {r["outcome"]: r for r in records("coil_neighbor_fits", sample="main")}
    rel = (1 + float(fits["mid"]["feb_pct"]) / 100) / (1 + float(fits["step"]["feb_pct"]) / 100)
    assert isclose(100 * (rel - 1), float(fits["relative"]["feb_pct"]), abs_tol=1e-6)
    assert float(fits["relative"]["low"]) < 0 < float(fits["relative"]["high"])
    (cleaned,) = records("event_mask", padding_min="30", period="all", mode="masked")
    assert int(cleaned["blocks"]) == 112470 and 27 < float(cleaned["ratio_pct"]) < 28
    (joint,) = records("ground_joint", sample="all")
    assert int(joint["nights"]) == 67 and 33 < float(joint["ambient_pct"]) < 34
    (probe,) = records("thermal_band", sensor="TG11A", sample="main", predictor="prior_drop")
    assert int(probe["hours"]) == 526 and abs(float(probe["reduction_pct"])) < 0.08

    for source, expected in (("impact_intervals", (868, 18, 3)), ("impact_validation", (347, 6, 2))):
        intervals = [r for r in records(source) if int(r["blocks"]) >= 60]
        counts = [len(intervals)]
        for field in ("similarity", "shift_similarity"):
            best = sorted(intervals, key=lambda r: (-float(r[field]), r["begin"]))[:20]
            counts.append(sum(bool(r["nearby_A_C"]) for r in best))
        assert tuple(counts) == expected

    assert len(records("ground_archive")) == 164
    hours = records("ground_hours")
    assert len(hours) == 41 and sum(int(r["segments"]) >= 89 for r in hours) == 40
    lags = records("ground_lags")
    region = [r for r in lags if 1.15 <= abs(float(r["seconds"])) <= 1.65]
    for series in ("all", "first", "second"):
        best = max(region, key=lambda r: abs(float(r[series])))
        assert best["seconds"] == "1.3855"
    real = sum(float(r["all"]) ** 2 for r in region)
    shifted = sum(float(r["all_shift"]) ** 2 for r in region)
    assert 4.5 < (real / shifted) ** 0.5 < 4.6
    nights = records("ground_nights")
    assert len(nights) == 8 and sum(int(r["hours"]) for r in nights) == 40
    (summary,) = records("ground_compare", comparison="nights")
    for field in ("ratio", "arrival"):
        r = correlation([float(v["hadley"]) for v in nights], [float(v[field]) for v in nights])
        assert isclose(r, float(summary[field]), abs_tol=1e-6)
    (other,) = records("ground_sites", sample="no_cold", model="annual", scale="hour", band="mid")
    assert (
        int(other["hours"]) == 136 and 0 < float(other["s15_s14"]) < 0.03 and float(other["s15_s16"]) < 0
    )


def check_between_sites():
    hours = rows("night/between_sites_hours.csv")
    assert len(hours) == 525
    centers = {}
    counts = {}
    for r in hours:
        key = r["midnight"], int(r["hours"])
        if int(r["regular"]) >= 180:
            centers.setdefault(key, set()).add(r["station"])
    for (midnight, h), sites in centers.items():
        if sites == {"S14", "S15", "S16"}:
            counts.setdefault(midnight, [0, 0])[h > 0] += 1
    kept = [v for v in counts.values() if min(v) >= 2]
    assert len(kept) == 26 and sum(map(sum, kept)) == 140
    fits = {r["comparison"]: r for r in rows("night/between_sites.csv")
            if r["screen"] == "all" and r["omitted_year"] == "none"}
    first, center, last = (1 + float(fits[k]["ratio_pct"]) / 100 for k in ("S14", "S15", "S16"))
    assert first < 1 and last < 1 and center > 1
    ratio = 100 * (center / (first * last) ** .5 - 1)
    assert isclose(ratio, float(fits["vs_mean"]["ratio_pct"]), abs_tol=1e-7)
    assert float(fits["vs_mean"]["low"]) < 0 < float(fits["S15"]["low"])
    omitted = rows("night/between_sites_drop.csv")
    assert len(omitted) == 26 and all(19 < float(r["S15"]) < 25 for r in omitted)


def check_between():
    predictions = rows("night/between_predictions.csv")
    hours = rows("night/between_hours.csv")
    assert len(hours) == len(predictions) == 204
    checks = {}
    for p, h in zip(predictions, hours, strict=True):
        assert p["midnight"] == h["midnight"] and p["center"] == h["center"]
        assert bool(h["score"]) == (int(h["clean"]) >= 180)
        if h["score"]:
            side = int(h["hours"]) > 0
            branch = checks.setdefault(h["midnight"], [[], []])[side]
            branch.append([log(float(h["score"]) / float(p[m])) ** 2 for m in ("annual", "flat")])
    assert sum(bool(h["score"]) for h in hours) == 185
    nights = [s for s in checks.values() if min(map(len, s)) >= 2]
    assert len(nights) == 31 and sum(len(side) for night in nights for side in night) == 175
    losses = []
    for night in nights:
        losses.append([sum(sum(r[i] for r in side) / len(side) for side in night) / 2 for i in range(2)])
    assert sum(a < b for a, b in losses) == 21
    errors = [(sum(col) / len(col)) ** 0.5 for col in zip(*losses, strict=True)]
    assert [round(v, 6) for v in errors] == [.068681, .075411]
    samples = {r["sample"]: r for r in rows("night/between_selection.csv")}
    assert [samples[k]["wins"] for k in ("24h", "restored", "other")] == ["12", "12", "9"]
    assert all(float(samples[str(y)]["ratio_pct"]) > 0 for y in range(1975, 1978))
    ratio = [float(r["feb_pct"]) for r in rows("night/between_quiet.csv")
             if r["metric"] == "ratio" and r["screen"] == "all"]
    assert [round(r, 1) for r in ratio] == [24.0, 23.7, 28.6, 28.2]

    scores = {r["metric"]: float(r["feb_vs_aug_pct"]) for r in rows("night/bit_scores.csv")
              if r["sample"] == "all"}
    assert 8 < scores["parity"] < scores["mod4"] < scores["ordinary"] < 13
    assert sum(int(r["valid_pairs"]) for r in rows("night/bit_control.csv")) == 61_592_997
    model = rows("night/resistor.csv")[-1]
    assert 80 < float(model["observed_counts2"]) / float(model["resistor_320k_counts2"]) < 81
    shift, = [r for r in rows("night/profile_shift.csv") if r["sample"] == "main" and r["model"] == "shift"]
    assert round(float(shift["feb_minus_aug_h"]), 1) == 32.5
    paired = [r for r in rows("night/coherence_fits.csv") if r["channel"] == "MHZ" and r["band"] == "low"]
    assert sum(int(r["above"]) for r in paired) == 70


def check_servo():
    def selected(name, **values):
        return [
            r
            for r in rows(f"night/{name}.csv")
            if all(r[k] == v for k, v in values.items())
        ]

    hour, = selected("leveling_pattern", case="xa_hour", cut="10", spacing="36")
    assert (hour["peaks"], hour["misses4"], hour["signs"]) == ("4047", "0", "--+-")
    july, = selected("leveling_reference", start="1971-07-31T22:35", spacing="36")
    assert (july["matches"], july["pairs"], july["lag"]) == ("719", "730", "191")
    heater = selected("leveling_heater", receipts="1")
    loud = [r for r in heater if float(r["rms_before"]) > 1]
    assert len(heater) == 25 and [float(r["z_before"]) for r in loud] == [846, 413]
    assert all(float(r["rms_after"]) < .57 for r in loud)
    pauses = rows("night/leveling_pauses.csv")
    assert len(pauses) == 4
    for row in pauses:
        assert 107 <= float(row["seconds"]) < 110 and row["non_increasing"] == "0"
        assert 419 <= int(row["x_first"]) <= 424 and 606 <= int(row["x_last"]) <= 607
    band, = selected("leveling_band", axis="X", low="406", high="617", radius="1.5")
    assert band["outside"] == band["outside_pulses"] == "2808"
    assert int(band["inside"]) - int(band["inside_pulses"]) == 350

    scores = selected("crossover", sample="main", target="pooled")
    assert len(scores) == 5 and all(r["hours"] == "447" and r["test"] == "34" for r in scores)
    order = sorted(scores, key=lambda r: float(r["log_rmse"]))
    assert [r["model"] for r in order] == ["annual", "lunar12", "reverse", "flat", "sidereal"]
    paired, = selected("crossover_comparison", sample="main", target="pooled", alternative="sidereal")
    assert paired["annual_wins"] == "26" and float(paired["block_lo"]) > 0
    early, late, pooled = selected("crossover_influence", alternative="flat", removed="2")
    assert late["dates"] == "1977-07-15 1977-08-14"
    assert float(late["mse_skill"]) < 0 < float(pooled["mse_skill"]) < float(early["mse_skill"])


def check_leveling():
    hours = sorted(rows("night/excursions.csv"), key=lambda r: float(r["r189"]))
    assert len(hours) == 882 and hours[-1]["center"] == "1971-09-22T11:00:00"
    assert float(hours[-2]["r189"]) < 0.35 and float(hours[-1]["r189"]) > 0.994
    receipts = [r for r in rows("night/leveling.csv") if r["octal"] == "072"]
    assert [round(float(r["rms"]), 2) for r in receipts[:4]] == [18.83, 0.69, 0.79, 19.15]
    assert [r["side"] for r in receipts[:4]] == ["before", "after"] * 2
    t = [datetime.fromisoformat(r["receipt_utc"]) for r in receipts[::2]]
    assert (t[1] - t[0]).total_seconds() == 179.924
    for channel in ("mh1", "mh2", "mhz"):
        a, b, c, d = (float(r[channel]) for r in receipts[:4])
        assert a > b and c < d
    sites = rows("night/leveling_sites.csv")
    assert [r["station"] for r in sites] == ["S12", "S14", "S15"]
    assert sites[0]["present"] == "0" and float(sites[1]["r189"]) < .02
    assert float(sites[2]["r189"]) > .994
    controls = [r for r in receipts if r["receipt_utc"] >= "1971-09-22T16:00"]
    assert len(controls) == 24 and max(float(r["rms"]) for r in controls) < 0.74
    trace = rows("night/leveling_trace.csv")
    assert [float(r["seconds"]) for r in trace if r["octal"] == "072"] == [0, 179.924]
    periods = [
        r
        for r in rows("night/leveling_series.csv")
        if r["start"] >= "1971-09-22T04:00" and r["end"] < "1971-09-22T13:53:18"
    ]
    assert len(periods) == 648 and min(float(r["r189"]) for r in periods) > 0.977
    tempo = rows("night/leveling_tempo.csv")
    assert [int(r["slots"]) for r in tempo] == [269, 206, 189, 189]
    assert all(int(r["five_slots"]) == 943 and float(r["five_peak"]) > .997 for r in tempo[2:])
    events = rows("night/leveling_controls.csv")
    assert len(events) == 69 and len({r["start_x"] for r in events}) == 21
    usable = [r for r in events if r["before_rms"] and r["after_rms"]]
    assert len(usable) == 65
    peaks = sorted((float(r[key]), r["z"]) for r in usable for key in ("before_r189", "after_r189"))
    assert [t for _, t in peaks[-2:]] == [receipts[2]["receipt_utc"], receipts[0]["receipt_utc"]]
    assert peaks[-3][0] < .663
    scans = rows("night/leveling_scan.csv")
    assert len(scans) == 18 and all(abs(int(r["peak_minus_actual_frames"])) <= 8 for r in scans)
    assert min(float(r["observed"]) for r in scans) > 21.6
    assert max(float(r["nonoverlap_peak"]) for r in scans) < 4.91
    base = next(r for r in scans if r["width"] == "50" and r["guard"] == "4")
    assert base["positions"] == "127782" and base["at_least_as_high"] == "1"
    assert base["peak_utc"] == receipts[0]["receipt_utc"]


def check_nights():
    data = rows("night/midnights.csv")
    assert len(data) == 76 and [r["utc"] for r in data] == [r["utc"] for r in rows("night/dates.csv")]
    assert all(int(r["blocks"]) >= 1080 and r["complete_blocks"] == "0" for r in data)
    anchor = datetime(1972, 2, 1)
    for subset, expected in [(data[:9], 0.7253), (data[9:42], 0.5467), (data[42:], 0.6707)]:
        phase = [cos(2 * pi * (utc(r) - anchor).total_seconds() / (86400 * 365.2422)) for r in subset]
        assert isclose(
            correlation(phase, [log(float(r["median_rms"])) for r in subset]), expected, abs_tol=0.00005
        )
    later = [r for r in rows("night/nights.csv") if r["site"] == "15" and r["split"] == "test"]
    assert len(later) == 34
    assert isclose(
        correlation(
            [float(r["centered_dex"]) for r in later], [float(r["prediction_dex"]) for r in later]
        ),
        0.600754,
        abs_tol=0.000001,
    )


def check_sunshield():
    readings = rows("probes/readings.csv")
    rejected = [(r["slot"], r["rejection"]) for r in readings if r["rejection"]]
    assert rejected == [("24", "invalid_hk"), ("25", "bit_error")]
    scans = [r for r in rows("probes/scans.csv") if r["slot"] == "27"]
    assert [r["persistent"] for r in scans] == ["0", "1", "0"]
    assert [r["values"] for r in scans] == ["158 157 157 157", "169 169", "169 171"]
    hits = [
        r for r in rows("probes/thermal_hits.csv") if r["event"] == "paired" and int(r["value1"]) <= -2
    ]
    assert [(r["utc1"][11:], r["value2"]) for r in hits] == [
        ("17:10:41.450", "3"),
        ("17:28:48.185", "4"),
    ]
    first, *controls, total = rows("probes/thermal.csv")
    assert (first["pairs"], first["down_at1"], first["both"]) == ("1580", "2", "2")
    for field, n in [("pairs", 18805), ("skip_pairs", 18802), ("ge2", 0), ("down_at1", 0)]:
        assert sum(int(r[field]) for r in controls) == int(total[field]) == n
    eclipse = rows("probes/steps.csv")[0]
    assert (eclipse["pairs"], eclipse["down_ge3"]) == ("3727", "0")


def check_stations():
    for field, metric, expected in [
        ("blocks", "rms", (62, 0.095, 0.615, -0.256)),
        ("clean_blocks", "clean_rms", (59, 0.063, 0.590, -0.266)),
    ]:
        common = {}
        for r in rows("night/simultaneous.csv"):
            if int(r[field]) >= 1080:
                common.setdefault(utc(r), {})[r["station"]] = log(float(r[metric]))
        dates = [d for d, group in common.items() if len(group) == 3]
        phase = [
            cos(2 * pi * (d - datetime(1972, 2, 1)).total_seconds() / (86400 * 365.2422)) for d in dates
        ]
        scores = [correlation(phase, [common[d][s] for d in dates]) for s in ("S14", "S15", "S16")]
        assert (len(dates), *(round(x, 3) for x in scores)) == expected
        for year in range(1972, 1978):
            x, y = zip(*[(p, common[d]["S15"]) for d, p in zip(dates, phase) if d.year == year])
            assert correlation(x, y) > 0
    for sensor, n, score in [("TC11", 40, 0.003), ("TC21", 39, 0.005)]:
        matched = [r for r in rows("night/matched.csv") if r["temperature_k"] and r["sensor"] == sensor]
        assert len(matched) == n
        x, y = zip(*[(float(r["temperature_k"]), log(float(r["rms"]))) for r in matched])
        assert round(correlation(x, y), 3) == score


def check_calibration():
    gain = rows("night/gain.csv")
    assert len(gain) == 76 and all(0 <= float(r["median4"]) <= 0o25 for r in gain)
    assert [sum(int(r[k]) for r in gain) for k in ("n4", "db0", "cmd067")] == [26746, 26744, 0]
    pulses = rows("night/pulses.csv")
    assert len(pulses) == 23 and all(
        (float(r["signed_median5"]) > 0) == (r["sp_after"] == "on") for r in pulses
    )
    band = rows("night/band.csv")
    assert len(band) == 57 and all(min(int(r["n1"]), int(r["n2"])) >= 70 for r in band)
    ratios = [float(r["on_off"]) for r in rows("night/switches.csv") if r["on_off"]]
    assert (len(ratios), sum(x > 1 for x in ratios), round(median(ratios), 4)) == (63, 34, 1.0133)


def check_motion():
    minutes = rows("nearby/motion_minutes.csv")
    for mode in ("xyz", "valid_pairs"):
        points = [r for r in minutes if r["measure"] == mode and r["coverage"] == "0.9" and r["median"]]
        ordered = sorted(points, key=lambda r: -float(r["median"]))
        assert [r["start_utc"] for r in ordered[:3]] == ["17:10:00", "17:08:00", "17:28:00"]
        if mode == "xyz":
            assert len(ordered) == 320
    grids = rows("nearby/motion_offsets.csv")
    assert len(grids) == sum(int(r["both_in_three"]) for r in grids) == 60
    assert sum(int(r["both_in_two"]) for r in grids) == 35
    peaks = rows("nearby/horizontal.csv")
    assert [(r["center_utc"], r["rank"]) for r in peaks[:2]] == [("17:10:07", "1"), ("17:29:15", "2")]
    calls = [r for r in rows("nearby/calls.csv") if r["role"] == "pilot"]
    assert len(calls) == 50
    for target, key, rank in [
        ("17:10:43", "ratio20", 1),
        ("17:28:30", "ratio36", 2),
        ("17:10:43", "best", 5),
        ("17:28:30", "best", 3),
    ]:
        assert sorted(calls, key=lambda r: float(r[key]))[rank - 1]["utc"] == target
    changes = [r for r in rows("probes/matching_events.csv") if r["both"] == "1"]
    assert sorted(r["start_utc"][:10] for r in changes) == [
        "1971-08-01",
        "1971-08-01",
        "1974-06-04",
        "1975-11-18",
    ]


def check_instruments():
    nights = rows("night/heater.csv")
    assert len(nights) == 76
    assert sum(int(r["auto_off"]) for r in nights) == 327
    assert [r["utc"][:10] for r in nights if int(r["auto_off"])] == ["1974-09-16"]
    scores = rows("night/receiver_scores.csv")
    main = next(r for r in scores if r["test"] == "dominant_30")
    assert int(main["dates"]) == 76 and round(float(main["within_id_pct"]), 2) == 8.59
    recovery = [r for r in rows("night/recovery.csv") if r["window"] == "full"]
    ranked = sorted(recovery, key=lambda r: float(r["curve_pct"]))
    assert len(ranked) == 56 and ranked[5]["utc"].startswith("1974-09-16")
    components = rows("night/components.csv")
    assert len(components) == 3 * len(nights)
    for mode, n, expected in [("00", 54, 0.207), ("01", 22, -0.212)]:
        group = [r for r in components if r["mode"] == mode and r["channel"] == "MHZ"]
        assert len(group) == n and min(int(r["n_clean"]) for r in group) >= 1080
        seasonal = [
            cos(2 * pi * (utc(r) - datetime(1972, 2, 1)).total_seconds() / (86400 * 365.2422))
            for r in group
        ]
        for col in ("rms", "clean_rms"):
            assert round(correlation(seasonal, [log(float(r[col])) for r in group]), 3) == expected
        assert correlation(seasonal, [log(float(r["shz"])) for r in group]) > 0.61


def check_gap():
    blanks = [r for r in rows("magnetic.csv") if not r["x_nt"]]
    missing = [r for r in blanks if r["utc"] < "1971-08-01T17:10"]
    assert [r["utc"] for r in blanks[len(missing) :]] == ["1971-08-01T17:28:46.676"]
    frames = rows("continued.csv")
    assert len(missing) == 106 and [int(r["slot"]) for r in frames] == list(range(33, 86))
    assert {r["receiver"] for r in frames} == {"3"}
    assert (
        max(abs((utc(r) - utc(m)).total_seconds()) for r, m in zip(frames, missing[::2], strict=True))
        <= 0.002
    )
    gaps = sorted(rows("interruptions.csv"), key=lambda r: -float(r["separation_s"]))
    assert len(gaps) == 24 and int(gaps[0]["missing"]) == 106
    long = [int(r["good_frames"]) for r in gaps if float(r["separation_s"]) > 3]
    assert len(long) == 10 and long[0] == 53 and sum(long[1:]) == 1
    vectors = {r["utc"]: r for r in rows("magnetic.csv")}
    for edge in rows("edges.csv"):
        before, after = vectors[edge["start_utc"]], vectors[edge["end_utc"]]
        steps = [s for s in rows("edge_steps.csv") if s["edge"] == edge["edge"]]
        assert len(steps) == 7
        for axis in "abc":
            assert sum(int(s[axis]) for s in steps) == int(edge["sum_" + axis])
        for axis in "xyz":
            delta = float(after[axis + "_nt"]) - float(before[axis + "_nt"])
            assert isclose(delta, float(edge["d" + axis]), abs_tol=0.001)
    assert [r["sum_a"] for r in rows("edges.csv")] == ["-111", "37"]
    for row in rows("precision.csv"):
        if row["method"] == "learned":
            assert int(row["within_limit"]) > 0.95 * int(row["n"])


def check_sampling():
    trials = rows("night/sampling.csv")
    assert len(trials) == 380
    tests = [r for r in trials if abs(int(r["offset_d"])) == 1 and r["p50"]]
    assert len(tests) == 147 and min(int(r["paired"]) for r in tests) >= 23
    for q in ["10", "50"]:
        assert all(float(r["spread" + q]) < float(r["contiguous" + q]) for r in tests)
    direct = [r for r in rows("night/singles.csv") if r["control"] == "contiguous"]
    assert [sum(int(r[key]) for r in direct) for key in ("pairs", "spread_wins", "ties")] == [
        5173,
        4533,
        1,
    ]
    quiet = [
        r
        for r in rows("night/quiet_scores.csv")
        if r["sample"] == "shared"
        and r["screen"] == "clean"
        and r["minutes"] == "360"
        and r["period"] in ("all", "later")
    ]
    assert len(quiet) == 6 and all(float(r["p10_pct"]) > 0 for r in quiet)
    assert [int(r["n"]) for r in quiet] == [70] * 3 + [30] * 3
    pairs = [r for r in rows("night/mux_scores.csv") if r["subset"][0].isdigit()]
    assert len(pairs) == 24 and all(float(r["contrast_pct"]) > 0 for r in pairs)


def check_month():
    daily = rows("daily.csv")
    assert len(daily) == 28 and sum(int(r["vectors"]) for r in daily) == 7861624
    gaps = rows("month.csv")
    assert len(gaps) == 232 and all(float(r["separation_s"]) > 3 for r in gaps)
    for r in gaps:
        assert float(r["weaker_nT"]) == min(float(r[k]) for k in ("before_nT", "after_nT"))
        assert (r["preserved"] == "1") == (2 * int(r["good_frames"]) >= 0.9 * int(r["missing"]))
    strong = [r for r in gaps if float(r["weaker_nT"]) >= 40]
    assert len(strong) == 1 and strong[0]["next_valid"] == daily[0]["peak_utc"]
    assert strong[0]["good_frames"] == "53" and strong[0]["commands"] == "123@17:09:33.831"
    kept = [r for r in gaps if r["preserved"] == "1"]
    assert len(kept) == 70 and all(r["bounded"] == "1" for r in kept)
    assert sum(not r["boundary"] for r in kept) == 58
    axes = [
        (r["axis_before"], r["axis_after"]) for r in kept if r["axis_before"] and r["axis_after"]
    ]
    assert len(axes) == 44 and sum(a[1] == b[1] and a[0] != b[0] for a, b in axes) == 15


def check_extraction():
    trace = {r["utc"]: float(r["forward_10s"]) for r in rows("nearby/core.csv")}
    assert len(trace) == 600 and max(trace, key=trace.get) == "09:47:44"
    calls = rows("nearby/voice.csv")
    assert all(trace[r["utc"]] == float(r["sp"]) for r in calls)
    counts, others = [
        [trace[r["utc"]] for r in calls if r["counting"] == flag] for flag in ("1", "0")
    ]
    assert (len(counts), len(others)) == (12, 71) and min(counts) > median(others)
    wins = sum((x > y) + 0.5 * (x == y) for x in counts for y in others)
    assert round(wins / len(counts) / len(others), 4) == 0.8339
    full, trimmed = rows("nearby/limits.csv")
    assert [r["above_other_median"] for r in (full, trimmed)] == ["12", "12"]
    assert [r["rank_094744"] for r in (full, trimmed)] == ["1", "5"]
    final = rows("nearby/release.csv")
    medians = [
        median(float(r["sp"]) for r in final if a <= float(r["s_after_095100"]) < a + 5)
        for a in (49, 54)
    ]
    assert [round(x, 2) for x in medians] == [35.83, 106.88]
    clean = [r for r in final if r["limit"] == "0"]
    for a, expected in [(49, 35.83), (54, 106.12)]:
        values = [float(r["sp"]) for r in clean if a <= float(r["s_after_095100"]) < a + 5]
        assert round(median(values), 2) == expected


def check_transfer():
    trials = [
        r
        for r in rows("night/transfer_trials.csv")
        if r["offset_d"] != "0" and r["station"] != "S15" and r["control"] == "contiguous"
    ]
    assert len(trials) == 4 and all(
        3 * int(r["spread_window_wins"]) >= 2 * int(r["windows"]) for r in trials
    )
    assert [
        sum(int(r[k]) for r in trials)
        for k in ("windows", "spread_window_wins", "pairs", "spread_wins")
    ] == [274, 273, 9543, 7603]
    fits = [
        r
        for r in rows("night/transfer_calendar.csv")
        if r["outcome"] == "p50" and r["span"] == "all"
    ]
    assert len(fits) == 15 and all(int(r["dates"]) == 54 for r in fits)
    for r in fits:
        if r["station"] in ("ratio", "S15", "S15/S16"):
            assert float(r["omit_year_min_pct"]) > 0
        if r["station"] == "S16":
            assert float(r["omit_year_max_pct"]) < 0
    local = [
        r
        for r in rows("night/local_clock_scores.csv")
        if r["clock"] == "local"
        and r["offset_d"] == "0"
        and r["period"] == "all"
        and r["coverage"] == "matched"
        and r["station"] == "S15/S16"
    ]
    assert sorted((int(r["n"]), round(float(r["contrast_pct"]), 1)) for r in local) == [
        (16, 11.1),
        (27, 15.7),
    ]
    after = [
        r
        for r in rows("night/twilight_scores.csv")
        if r["clock"].startswith("dusk")
        and r["period"] == "all"
        and r["offset"] == "0"
        and r["hours"] == "24"
    ]
    assert len(after) == 3 and all(
        r["n"] == "42" and 8.8 < float(r["contrast_pct"]) < 10.7 for r in after
    )


def check_lifts():
    solo = [r for r in rows("nearby/solo.csv") if r["metric"] == "SP"]
    scores = [float(r["score"]) for r in solo]
    lifts = [i for i, r in enumerate(solo) if r["label"] == "lift"]
    others = [float(r["score"]) for r in solo if r["label"] == "other"]
    assert lifts == [23, 41] and len(others) == 10 and len(scores) == 91
    weaker = min(scores[i] for i in lifts)
    assert weaker > median(others)
    ranks = [i for i, v in enumerate(scores[:-18]) if min(v, scores[i + 18]) >= weaker]
    assert ranks == [23, 24]
    assert all(r["pass"] == "0" for r in rows("nearby/direction_scores.csv"))
    stem = {r["video_s"]: r for r in rows("nearby/stem.csv")}
    assert [int(stem[t]["x"]) for t in ("51.0", "52.2", "54.9")] == [135, 149, 129]
    posture = rows("nearby/posture.csv")
    assert len(posture) == 42 and all(float(r["lift"]) > float(r["lean"]) for r in posture)
    ratios = [
        float(r["lift"]) / float(r["lean"])
        for r in posture
        if r["seconds"] == "5" and r["channel"] == "SP" and 3 <= int(r["offset"]) <= 5
    ]
    assert [round(r, 2) for r in ratios] == [2.57, 2.78, 2.77]


def check_shade():
    controls = rows("cutoff.csv")
    off = [r for r in controls if r["event"] == "shutdown"]
    (command,) = [r for r in off if r["channel"] == "command"]
    assert command["reading"] == "031"
    cells = [r for r in off if r["channel"] in {"AX4", "AX5", "AX6"} and utc(r) > utc(command)]
    assert len(cells) == 66 and all(r["reading"] == "0" for r in cells)
    assert [r["reading"] for r in off if r["channel"] == "AX2"] == ["91"] * 44
    cold = [int(r["reading"]) for r in controls if r["event"] == "eclipse" and r["channel"] == "AX2"]
    assert cold == [91, 93, 96, 98, 101]
    assert all(2.46 <= float(r["nine_s"]) <= 2.68 for r in rows("shade.csv"))


def check_lags():
    (later,) = [
        r
        for r in rows("night/readout_scores.csv")
        if (r["limit"], r["period"], r["measure"]) == ("8", "later", "lag")
    ]
    assert later["n"] == "34" and round(float(later["r"]), 3) == 0.485
    sites = {
        r["station"]: r
        for r in rows("night/lag_scores.csv")
        if (r["mode"], r["period"], r["offset"]) == ("native", "all", "0")
    }
    assert len(sites) == 3 and all(r["n"] == "54" for r in sites.values())
    assert float(sites["S15"]["lag_min"]) > 0.06
    assert 0.05 < float(sites["S16"]["omit_last"]) / float(sites["S16"]["lag"]) < 0.06
    fits = [float(r["S15"]) for r in rows("night/influence.csv") if r["offset"] == "0" and r["omit"]]
    assert len(fits) == 54 and (round(min(fits), 1), round(max(fits), 1)) == (10.3, 12.4)


def check_history():
    search = rows("nearby/search.csv")
    assert len(search) == 12 and sum(int(r["hits"]) for r in search) == 249
    assert len({work for r in search for work in r["work_ids"].split()}) == 158
    lunar = HERE.parents[4]
    with (lunar / "events.csv").open() as fp:
        starts = [
            r["event"] for r in csv.DictReader(fp) if r["event"].startswith(("1971-213-", "1971-214-"))
        ]
    assert sorted(starts) == [
        "1971-213-2044",
        "1971-214-1202",
        "1971-214-1244",
        "1971-214-1352",
        "1971-214-2125",
    ]
    with gzip.open(lunar / "replication/five/calendar/sp15.csv.gz", "rt") as fp:
        catalog = [r for r in csv.DictReader(fp) if r["ID"] in {"32", "33", "54", "55"}]
    assert [r["DOY"] for r in catalog] == ["213", "213", "214", "214"]
    assert [r[k] for r, k in zip(catalog, ["End", "Start", "End", "Start"], strict=True)] == [
        "01/08/1971 13:18",
        "01/08/1971 18:33",
        "02/08/1971 09:00",
        "02/08/1971 13:21",
    ]
    work = rows("nearby/stages.csv")
    assert all(r["total"] == r["kept"] for r in work)
    for channel in ("SP", "LP"):
        for trim in ("0", "1"):
            levels = {
                r["task"]: float(r["median"])
                for r in work
                if r["metric"] == channel and r["trim"] == trim
            }
            assert levels["recovery"] > levels["disassembly"] > levels["both"]
    primary = {
        r["stage"]: float(r["fraction"])
        for r in rows("nearby/stages_pairs.csv")
        if (r["metric"], r["trim"], r["seconds"], r["inside"]) == ("SP", "0", "10", "0")
        and r["pairs"] != "0"
    }
    assert primary["all"] == 0.86364 and primary["omit_elbows"] == 0.70492
    assert primary["grip"] < 0.5
    still = [r for r in rows("nearby/pan.csv") if r["state"] == "still" and r["width"] == "10"]
    counts = [r for r in still if r["counting"] == "1"]
    assert len(still) == 16 and [r["utc"] for r in counts] == ["09:43:51", "09:51:52"]
    assert min(float(r["sp"]) for r in counts) > max(
        float(r["sp"]) for r in still if r["counting"] == "0"
    )


def check_tracking():
    solar = rows("simultaneous.csv")
    level = [r for r in solar if r["event"] == "level"]
    assert len(level) == 100 and {r["receiver"] for r in level} == {"3"}
    triplet = [
        (r["site"], r["channel"], int(r["count"]))
        for r in level
        if "17:10:40" <= r["utc"][11:] < "17:10:50"
    ]
    assert triplet == [("15", "AX5", 1), ("14", "AX6", 26), ("15", "AX6", 0)]
    dark = [int(r["count"]) for r in solar if r["event"] == "totality"]
    assert len(dark) == 99 and max(dark) == 3
    for site, channel, value in [("14", "AX6", 0), ("15", "AX5", 1), ("15", "AX6", 0)]:
        assert [
            int(r["count"])
            for r in solar
            if (r["event"], r["site"], r["channel"]) == ("totality", site, channel)
        ] == [value] * 11


def check_heaters():
    commands = [r for r in rows("night/cold_commands.csv") if r["octal"] == "076"]
    assert len(commands) == 4 and len(rows("night/heater15_commands.csv")) == 8
    groups = [[] for _ in range(5)]
    for r in rows("night/cold_short.csv"):
        k = sum(utc(c) < utc(r) for c in commands)
        assert k == int(r["commands"])
        if 0 < int(r["jump"]) <= 8:
            groups[k].append(float(r["frac"]))
    assert [len(g) for g in groups] == [60, 11, 12, 14, 62]
    assert [round(100 * median(g), 1) for g in groups] == [54.3, 5.3, 28.1, 17.0, 32.5]
    (night,) = [r for r in rows("night/cold_band.csv") if r["utc"].startswith("1977-09-12")]
    assert round(100 * (1 - float(night["bins53_59"]) / float(night["full"]))) == 86
    effects = {
        r["removed"]: float(r["change"])
        for r in rows("night/cold_hadley_fit.csv")
        if r["period"] == "all"
    }
    assert round(100 * effects["bins53_59"] / effects["full"]) == 69


def check_borehole():
    clocks = rows("borehole_clock.csv")
    assert len(clocks) == 7 and median(float(r["start_utc_second"]) for r in clocks) == 13.4
    video = rows("borehole_tv.csv")
    assert len(video) == 84 and all(99 <= float(r["drill_x"]) <= 103 for r in video)
    for cell, count, second in [("AX5", "1", 27.446), ("AX6", "0", 36.503)]:
        data = [r for r in rows("borehole.csv") if r["cell"] == cell]
        assert [r["layout"] for r in data] == ["report", "map", "adverse"]
        assert [float(r["center_ray_m"]) for r in data] == [8.007, 6.24, 3.829]
        for r in data:
            assert r["count"] == count and float(r["clip_s"]) == second
            assert float(r["min_az_deg"]) > 106 and float(r["north_gap_m"]) > 2.9


def check_shape():
    film = rows("nearby/boots.csv")
    nominal = {r["action"]: r for r in film if r["width"] == "5" and r["shift_s"] == "0"}
    assert float(nominal["release"]["sp"]) > float(nominal["walk"]["sp"])
    for width, larger in [("3", "release"), ("5", "walk")]:
        scenes = [r for r in film if r["action"] in ("release", "walk") and r["width"] == width]
        assert (
            max((r for r in scenes if r["shift_s"] == "0"), key=lambda r: float(r["lp"]))["action"]
            == larger
        )
    for trim in ("0", "1"):
        data = [r for r in rows("nearby/shape.csv") if r["trim"] == trim]
        assert len(data) == 165 and min(float(r["coverage"]) for r in data) > 0.8
        speech = [r for r in data if r["group"] == "speech"]
        for field, expected in [("score", 351), ("sp", 712.5 if trim == "1" else 710.5)]:
            counts = [float(r[field]) for r in speech if r["action"] == "count"]
            others = [float(r[field]) for r in speech if r["action"] == "other"]
            assert len(counts) == 12 and len(others) == 71
            assert sum((a > b) + 0.5 * (a == b) for a in counts for b in others) == expected
        scores = {
            r["action"]: float(r["score"]) for r in data if r["group"] == "film" and r["shift"] == "0"
        }
        assert scores["release"] > max(scores[k] for k in ("pivot", "carry", "walk"))


def check_matches():
    axes = {r["utc"]: r for r in rows("nearby/axes.csv")}
    assert len(axes) == 168
    matches = rows("nearby/match.csv")
    for pool, n, wins, used, ratio in [("after", 8, 8, 19, 1.62351), ("speech", 9, 8, 21, 1.22963)]:
        ratios, controls = [], set()
        targets = [r for r in matches if r["pool"] == pool and r["factor"] == "1.25"]
        assert len(targets) == 12
        for row in targets:
            call = axes[row["utc"]]
            eligible = [
                t
                for t, r in axes.items()
                if r["group"] == pool and all(0.8 <= float(r[k]) / float(call[k]) <= 1.25 for k in "xyz")
            ]
            assert eligible == row["controls"].split()
            if eligible:
                controls.update(eligible)
                typical = median(float(axes[t]["sp"]) for t in eligible)
                value = float(call["sp"]) / typical
                assert isclose(value, float(row["ratio"]), abs_tol=1e-5)
                ratios.append(value)
        assert len(ratios) == n and len(controls) == used
        assert sum(r > 1 for r in ratios) == wins and isclose(median(ratios), ratio, abs_tol=1e-5)

    def passed(r, pool):
        n = int(r["n_" + pool])
        return n >= 8 and 3 * int(r["wins_" + pool]) > 2 * n and float(r["ratio_" + pool]) > 1.2

    shifts = rows("nearby/rotations.csv")
    assert len(shifts) == 501 and sum(passed(r, "after") and passed(r, "speech") for r in shifts) == 26
    assert [r["matched"] for r in rows("nearby/spacing.csv")[:3]] == ["39", "7", "3"]


def check_solo_matches():
    grid = [r for r in rows("nearby/solo_match.csv") if r["factor"] == "1.25"]
    both = set(range(10))
    for group, target, total, need in [("solo", 1, 1, 2), ("joint", 5, 4, 8)]:
        data = [r for r in grid if r["group"] == group]
        for pool in ("station", "stable"):
            first = next(r for r in data if r["pool"] == pool and r["shift"] == "0")
            assert int(first["matched"]) == int(first["wins"]) == target
        kept = {int(r["shift"]) for r in data if r["pool"] == "station" and int(r["matched"]) >= need}
        assert len(kept) == total
        both &= kept
    assert not both
    later = [r for r in rows("nearby/solo_axes.csv") if r["pool"] == "after"]
    assert [int(r["n"]) for r in later] == [2, 1]
    assert [round(100 * (float(r["ratio"]) - 1)) for r in later] == [22, 140]
    settings = rows("nearby/effort_gain.csv")
    sp = [int(r["value"]) for r in settings if r["slot"] == "68"]
    assert len(sp) == 103 and sp[0] == 54 and set(sp[1:]) == {109, 110}
    assert [r["utc"] for r in settings if r["accepted_octal"] == "067"] == ["1971-08-01T16:59:48.202"]


def check_shunt():
    data = rows("night/shunt.csv")
    before = [r for r in data if r["utc"] < "1977-03-12"]
    after = data[len(before) :]
    assert len(before) == 69 and len(after) == 7
    assert min(float(r["amplitude"]) for r in before) > 7.45
    assert max(float(r["amplitude"]) for r in after) < 0.23
    for group, steps, pairs in [(before, 196009, 200711), (after, 5, 106299)]:
        assert sum(int(r["side_pairs"]) for r in group) == pairs
        assert sum(int(r["side_steps"]) for r in group) == steps
    fit = {(r["subset"], r["measure"]): float(r["contrast_pct"]) for r in rows("night/shunt_fit.csv")}
    assert [round(fit["both", k], 1) for k in ("high", "low")] == [9.2, 9.7]
    assert [round(fit["all", k], 2) for k in ("raw", "plate_adjusted")] == [10.26, 10.27]


def check_bracing():
    def nominal(name):
        return {
            r["scene"]: float(r["sp"])
            for r in rows(name)
            if r["width"] == "10" and r["shift"] == "0" and r["sp"]
        }

    brace = nominal("nearby/brace.csv")
    crouch = nominal("nearby/crouch.csv")
    assert [round(brace[k], 1) for k in ("toes", "pivot", "pull_1", "pull_2")] == [
        37.1,
        38.1,
        77.5,
        85.2,
    ]
    assert round(crouch["pickup"], 1) == 38.3
    assert all(crouch[k] == brace[k] for k in ("pull_1", "pull_2"))
    soil = rows("nearby/pressure.csv")
    assert [int(r["drum_index"]) for r in soil] == list(range(2, 8))
    assert all(110 <= float(r["load_n"]) <= 111.8 and brace[r["scene"]] == float(r["sp"]) for r in soil)
    assert brace["pull_1"] < max(float(r["peak_sp"]) for r in soil) < brace["pull_2"]


def check_exceedances():
    full = {
        int(r["shift"]): r
        for r in rows("nearby/edges.csv")
        if (r["job"], r["trim"], r["width"]) == ("full", "0", "10")
    }
    assert [int(full[i]["above"]) for i in range(-3, 4)] == [5, 6, 6, 6, 4, 4, 4]
    main = full[0]
    assert main["windows"] == "3694" and main["earliest_max"] == "09:57:15.108"
    assert (main["matched"], main["above_matched_median"], main["above_matched_max"]) == (
        "12",
        "12",
        "8",
    )
    limit = float(main["max_sp"])
    assert round(limit, 2) == 91.62
    calls = [r for r in rows("nearby/threshold.csv") if r["trim"] == "0" and r["width"] == "10"]
    assert len(calls) == 83
    for role, size, above in [("count", 12, 6), ("overlap", 26, 9), ("clear", 45, 0)]:
        group = [r for r in calls if r["role"] == role]
        assert len(group) == size and sum(float(r["score"]) > limit for r in group) == above
    hits = [r["utc"] for r in calls if r["role"] == "count" and float(r["score"]) > limit]
    assert hits == ["09:43:36", "09:43:38", "09:47:44", "09:49:49", "09:49:59", "09:51:52"]
    other = {
        r["begin_utc"]: float(r["max_clear"])
        for r in rows("nearby/between.csv")
        if r["trim"] == "0" and r["width"] == "10"
    }
    assert other["09:43:36"] < limit < other["09:41:07"]
    choices = [r for r in rows("nearby/disjoint.csv") if r["width"] == "10"]
    assert len(choices) == 56 and {int(r["above"]) for r in choices} == {2, 3, 4}
    nominal = [r for r in choices if r["trim"] == "0" and r["shift"] == "0"]
    assert sorted(int(r["above"]) for r in nominal) == [3, 3, 4, 4]
    for r in nominal:
        selected = r["call_utc"].split()
        assert len(selected) == 9 and sum(t in hits for t in selected) == int(r["above"])
        times = [datetime.strptime(t, "%H:%M:%S") for t in [*selected, "09:51:57"]]
        assert all((b - a).total_seconds() >= 10 for a, b in pairwise(times))


def check_pitch():
    peaks = [r for r in rows("nearby/flex_trend.csv") if r["metric"] == "peak"]
    assert len(peaks) == 28 and all(max(float(r["rho12"]), float(r["rho7"])) > -0.7 for r in peaks)
    observed = next(r for r in peaks if (r["trim"], r["width"], r["shift"]) == ("1", "10", "0"))
    assert [float(observed[k]) for k in ("first5", "final7", "rho12", "rho7")] == [
        5,
        5.4,
        -0.00353,
        -0.09009,
    ]


def check_antenna_motion():
    visit = rows("helix_native.csv")[:3]
    assert [r["window"] for r in visit] == ["before", "shift", "after"]
    assert [float(r["upper"]) for r in visit] == [202, 207, 203]
    assert all(float(r["roof"]) == 250 and float(r["mast"]) == 215 for r in visit)


def check_side():
    fresh = [r for r in rows("night/side.csv") if r["window"] == "previous_day"]
    assert len(fresh) == 6
    for r in fresh:
        assert 11.25 <= float(r["temp4_lag_s"]) <= 20.34
        assert float(r["temp4"]) > 0.58 and all(float(r[f"temp{i}"]) < 0.057 for i in (1, 2, 3, 5, 6))
    off = next(r for r in rows("night/side_cutoff.csv") if r["mode"] == "off")
    assert off["side_n"] == "1490" and off["nonzero"] == "0"
    scales = [float(r["per_4w"]) for r in rows("night/side_power.csv") if r["per_4w"]]
    assert len(scales) == 3 and min(scales) == 15.058 and max(scales) == 15.831


if __name__ == "__main__":
    check_bracing()
    check_exceedances()
    check_pitch()
    check_antenna_motion()
    check_side()
    check_borehole()
    check_shape()
    check_matches()
    check_solo_matches()
    check_shunt()
    check_visit()
    check_gap()
    check_month()
    check_extraction()
    check_lifts()
    check_shade()
    check_lags()
    check_history()
    check_tracking()
    check_heaters()
    check_transfer()
    check_sampling()
    check_motion()
    check_instruments()
    check_controls()
    check_sunshield()
    check_nights()
    check_night_timing()
    check_stress()
    check_ground()
    check_between_sites()
    check_between()
    check_servo()
    check_leveling()
    check_forecast()
    check_annual_controls()
    check_stations()
    check_calibration()
    print(
        "Verified the station visits, motion, orbit, solar and thermal controls, lunar nights and instruments"
    )
