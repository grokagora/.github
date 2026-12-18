"""Check the principal comparisons from the archived excerpts without network access."""

import csv
from datetime import datetime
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


if __name__ == "__main__":
    check_visit()
    check_motion()
    check_instruments()
    check_controls()
    check_sunshield()
    check_nights()
    check_stations()
    check_calibration()
    print(
        "Verified the station visits, motion, orbit, solar and thermal controls, lunar nights and instruments"
    )
