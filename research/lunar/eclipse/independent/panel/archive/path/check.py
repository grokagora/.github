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
        data = [r for r in rows("plate.csv") if r["start_band"] == band and Path(r["file"]).name in fresh]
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
        correlation([float(r["centered_dex"]) for r in later], [float(r["prediction_dex"]) for r in later]),
        0.600754,
        abs_tol=0.000001,
    )


if __name__ == "__main__":
    check_visit()
    check_controls()
    check_nights()
    print(
        "Verified the magnetic and solar timing, orbit, daylight controls, plate intervals and lunar nights"
    )
