"""Audit the one-bit review counts and optional packed pressure stream offline."""

import argparse
import csv
import hashlib
import json
import re
import zlib
from datetime import datetime, timedelta
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
CHANNELS = ("CDH", "CHZ")
BUDGETS = (5, 10, 20)
BASELINES = ("down", "up", "single", "energy", "local", "flanks", "power", "delay", "filtered")
METHODS = ("bits", *BASELINES, "sign", "density", "welch")
DAYS = tuple(f"2022-10-{day:02}" for day in range(1, 32))
SCOPES = ("month", "shift-1", "shift+1", *DAYS)
COUNTS = ("any", "half", "center", "complete", "both", "shared_clips", "labelled_selected")
# Independent UTC recount. Each entry gives the number of marks intersecting 1, 2, ... clips.
SPANS = {
    "2022-10-17": (252, 544, 1),
    "2022-10-18": (595, 743, 9),
    "2022-10-19": (1232, 3838, 45),
    "2022-10-20": (927, 1239),
    "2022-10-21": (47, 44),
    "month": (3053, 6408, 55),
    "shift-1": (3212, 6247, 58),
    "shift+1": (3048, 6401, 63, 1),
}
HOURS = 31 * 24
CLIPS = HOURS * 720
HOUR_BYTES = 720 * 500 // 8
PACKED = HOURS * HOUR_BYTES


def table(name, keys, expected):
    indexed = {}
    with (ROOT / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream):
            row = {k: int(v) if v.isdigit() else v for k, v in record.items()}
            key = tuple(row[k] for k in keys.split())
            assert key not in indexed, (name, key)
            indexed[key] = row
    assert indexed.keys() == set(expected), name
    return indexed


def quota(budget):
    return (708 * budget + 99) // 100


def expectation(scope, budget):
    k = quota(budget)
    return sum(
        count * (1 - Fraction(comb(708 - k, width), comb(708, width)))
        for width, count in enumerate(SPANS.get(scope, ()), start=1)
    )


def grades():
    rows = table(
        "october", "channel scope method budget", product(CHANNELS, SCOPES, METHODS, BUDGETS)
    )
    for channel, scope, budget in product(CHANNELS, SCOPES, BUDGETS):
        base = rows[channel, scope, "bits", budget]
        selected = quota(budget) * (24 if scope in DAYS else HOURS)
        total = sum(SPANS.get(scope, ()))
        null = float(expectation(scope, budget))
        for method in METHODS:
            key = (channel, scope, method, budget)
            row = rows[key]
            assert row["selected"] == selected and row["annotations"] == total, key
            assert row["labelled"] == rows["CDH", scope, "bits", 10]["labelled"], key
            assert 0 <= row["labelled_selected"] <= min(selected, row["labelled"]), key
            assert abs(float(row["random_expected"]) - null) < 1e-9, key
            for metric in ("half", "center"):
                assert 0 <= row["complete"] <= row[metric] <= row["any"] <= total, key
            assert 0 <= row["both"] <= min(row["any"], base["any"]), key
            assert row["any"] + base["any"] - row["both"] <= total, key
            assert 0 <= row["shared_clips"] <= selected, key
            if method == "bits":
                assert row["both"] == row["any"] and row["shared_clips"] == selected
            if budget != 5:
                smaller = rows[channel, scope, method, budget // 2]
                assert all(smaller[field] <= row[field] for field in COUNTS), key
            if scope == "month":
                daily = [rows[channel, day, method, budget] for day in DAYS]
                for field in ("annotations", "selected", "labelled", *COUNTS):
                    assert sum(r[field] for r in daily) == row[field], (key, field)
    assert rows["CDH", "month", "bits", 10]["labelled"] == 15968
    print(
        f"Verified {len(rows):,} rows across two sensors, 31 dates, two time shifts and three budgets."
    )
    return rows


def ratios(count, control, null):
    assert count > null and control > null
    return count / control, (count - null) / (control - null)


def compare(rows):
    # Counts, strongest prespecified method, strongest of all controls, shared with the former.
    expected = {
        ("CDH", 5): (1695, "power", 1727, 1727, 746),
        ("CDH", 10): (3260, "power", 3317, 3317, 1911),
        ("CDH", 20): (6270, "energy", 6270, 6270, 5067),
        ("CHZ", 5): (1673, "flanks", 1678, 1731, 592),
        ("CHZ", 10): (3134, "flanks", 3152, 3263, 1554),
        ("CHZ", 20): (5817, "flanks", 5788, 5980, 4186),
    }
    for (channel, budget), target in expected.items():
        scores = {m: rows[channel, "month", m, budget] for m in METHODS}
        best = max(BASELINES, key=lambda m: scores[m]["any"])
        count = scores["bits"]["any"]
        control = scores[best]["any"]
        wide = max(scores[m]["any"] for m in METHODS[1:])
        assert (count, best, control, wide, scores[best]["both"]) == target
        null = float(expectation("month", budget))
        raw, gain = ratios(count, control, null)
        assert min(raw, gain) >= 0.9
        if channel == "CHZ":
            assert scores["welch"]["any"] == wide
        print(
            f"{channel} {budget}% · {count:,} vs {control:,} ({best}), {null:,.2f} expected, "
            f"{raw:.2%} of count and {gain:.2%} of gain above random"
        )

    main = {m: rows["CDH", "month", m, 10] for m in METHODS}
    bits, power = main["bits"], main["power"]
    assert bits["any"] == main["density"]["any"] == 3260
    assert main["density"]["both"] == 2551
    assert (bits["any"] - power["both"], power["any"] - power["both"]) == (1349, 1406)
    assert power["shared_clips"] == 27033
    assert (bits["half"], power["half"], bits["complete"], power["complete"]) == (
        2768,
        2751,
        1235,
        1284,
    )
    assert (bits["labelled_selected"], power["labelled_selected"]) == (3272, 3352)
    assert max(r["labelled_selected"] for r in main.values()) == 3352
    assert (main["down"]["any"], main["delay"]["any"], main["sign"]["any"]) == (3190, 3149, 2973)
    print("Pressure at 10% · 1,911 marks shared with power. Pulse counts tied at 3,260.")


def sensitivity(rows):
    total = {m: rows["CDH", "month", m, 10]["any"] for m in METHODS}
    omissions = []
    failed = []
    for day in DAYS:
        if day not in SPANS:
            continue
        hits = {m: rows["CDH", day, m, 10]["any"] for m in METHODS}
        best = max(hits[m] for m in BASELINES)
        null = float(expectation(day, 10))
        if min(ratios(hits["bits"], best, null)) < 0.9:
            failed.append((day, hits["bits"], best))
        remaining = max(total[m] - hits[m] for m in BASELINES)
        omissions.append(
            ratios(total["bits"] - hits["bits"], remaining, float(expectation("month", 10)) - null)
        )
    assert failed == [("2022-10-21", 34, 48)]
    for values, target in zip(zip(*omissions), ((96.62, 99.20), (94.42, 98.45))):
        assert (round(100 * min(values), 2), round(100 * max(values), 2)) == target
    for scope, count, control in (("shift-1", 3263, 3310), ("shift+1", 3150, 3131)):
        assert rows["CDH", scope, "bits", 10]["any"] == count
        assert max(rows["CDH", scope, m, 10]["any"] for m in BASELINES) == control
    print(
        "All five date omissions passed. On October 21 alone, bits reached 34 of the best count of 48."
    )


def development():
    hits = {
        "casey_A": (255, 259),
        "casey_B": (782, 846),
        "california": (2614, 2707),
        "stellwagen": (12036, 11513),
        "azores": (3981, 4024),
    }
    rows = table("bit-development", "archive budget", product(hits, BUDGETS))
    for (archive, budget), row in rows.items():
        assert 0 < row["complete"] <= row["half"] <= row["any"] <= row["annotations"]
        assert row["shared"] <= min(row["any"], row["down"])
        assert row["any"] + row["down"] - row["shared"] <= row["annotations"]
        if budget == 10:
            assert (row["any"], row["down"]) == hits[archive]
    print("Confirmed the five development comparisons separately from the October test.")


def manifest(channel):
    sources = json.loads((ROOT / f"{channel}-sources.json").read_text(encoding="utf-8"))
    prefix = f"https://service.earthscope.org/fdsnws/dataselect/1/query?network=4U&station=SJO03&channel={channel}&location=--"
    assert len(sources) == 124
    for i, record in enumerate(sources):
        start = datetime(2022, 10, 1) + timedelta(hours=6 * i)
        end = start + timedelta(hours=6)
        assert record["file"] == start.strftime("%Y%m%dT%H.mseed")
        assert record["url"] == f"{prefix}&starttime={start.isoformat()}&endtime={end.isoformat()}"
        assert record["bytes"] > 0 and re.fullmatch("[0-9a-f]{64}", record["sha256"])
    assert sum(r["bytes"] for r in sources) == {"CDH": 1448349696, "CHZ": 798998528}[channel]


def storage(channel):
    manifest(channel)
    masks = table(f"{channel}-seals", "method budget", product(METHODS, BUDGETS))
    assert len({r["sha256"] for r in masks.values()}) == 39
    for (_, budget), row in masks.items():
        assert row["selected"] == quota(budget) * HOURS
        assert re.fullmatch("[0-9a-f]{64}", row["sha256"])
    hourly = table(f"{channel}-bytes", "hour", product(range(HOURS)))
    for (hour,), row in hourly.items():
        start = datetime(2022, 10, 1) + timedelta(hours=hour)
        assert row["utc"] == start.isoformat() + "Z"
        assert 0 < row["bits_set"] < HOUR_BYTES * 8
        assert row["payload"] == HOUR_BYTES and row["pcm"] == 16 * HOUR_BYTES
        assert 0 < row["deflate_payload"] < row["payload"]
        assert 0 < row["deflate_pcm"] <= row["pcm"]
        assert re.fullmatch("[0-9a-f]{64}", row["sha256"])
    fields = ("bits_set", "payload", "pcm", "deflate_payload", "deflate_pcm")
    totals = tuple(sum(r[field] for r in hourly.values()) for field in fields)
    assert (
        totals
        == {
            "CDH": (8623769, 33480000, 535680000, 4569464, 518183575),
            "CHZ": (9423831, 33480000, 535680000, 6541779, 365933466),
        }[channel]
    )
    _, packed, pcm, deflated, reference = totals
    print(
        f"{channel} · {packed:,} bytes vs {pcm:,} PCM ({pcm / packed:.0f}×), {reference / deflated:.2f}× after hourly DEFLATE."
    )
    return hourly


def timings():
    sizes = {
        "casey": 132885,
        "atlantic": 120960,
        "pacific": 335500,
        "azores": 120960,
        "CDH": CLIPS,
        "CHZ": CLIPS,
    }
    summary = table("timing", "stream", product(sizes))
    for (name,), row in summary.items():
        assert row["clips"] == sizes[name]
        assert row["bytes_in"] == (500 * row["clips"] + 7) // 8
        assert row["bytes_out"] == 8 * row["clips"]
        assert row["repeats"] == (31 if name in CHANNELS else 3)
        assert row["first_ns"] > 0 and 0 < row["min_ns"] <= row["median_ns"] <= row["max_ns"]
        for field in ("raw_payload_sha256", "raw_scores_sha256"):
            assert re.fullmatch("[0-9a-f]{64}", row[field])
        if name not in CHANNELS:
            continue
        runs = table(f"{name}-timing", "index", product(range(32)))
        for run in runs.values():
            assert all(run[k] == row[k] for k in ("bytes_in", "bytes_out", "clips"))
        samples = [runs[i,]["elapsed_ns"] for i in range(1, 32)]
        assert runs[0,]["elapsed_ns"] == row["first_ns"]
        assert min(samples) == row["min_ns"] and max(samples) == row["max_ns"]
        assert median(samples) == row["median_ns"] == {"CDH": 24475167, "CHZ": 27057250}[name]
        print(f"{name} · packed scoring only, median of 31 repeats {median(samples) / 1e6:.3f} ms.")
    return summary["CDH",]["raw_payload_sha256"]


def pressure(path, hours, digest):
    assert path.stat().st_size == 4412181
    stream = path.read_bytes()
    assert (
        hashlib.sha256(stream).hexdigest()
        == "330ed1bce49ce4b276f58b0bf5bcb5c484fb905e1affd005e8fe8b92c3807db7"
    )
    decoder = zlib.decompressobj()
    raw = decoder.decompress(stream, PACKED + 1)
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    assert len(raw) == PACKED and hashlib.sha256(raw).hexdigest() == digest
    counts = bytes(f"{i:b}".count("1") for i in range(256))
    for (i,), row in hours.items():
        block = raw[i * HOUR_BYTES : (i + 1) * HOUR_BYTES]
        assert hashlib.sha256(block).hexdigest() == row["sha256"], i
        assert sum(block.translate(counts)) == row["bits_set"], i
    print(f"Pressure stream matches all {len(hours)} hourly digests and bit counts.")


def mediterranean():
    rows = table(
        "med", "skip scope method budget", product((0, 12), ("all", "high"), METHODS, BUDGETS)
    )
    seals = table("med-seals", "skip method budget", product((0, 12), METHODS, BUDGETS))
    for (skip, scope, method, pct), r in rows.items():
        sealed = seals[skip, method, pct]
        assert re.fullmatch("[a-f0-9]{64}", sealed["sha256"])
        assert r["selected"] == sealed["selected"]
        assert 0 <= r["both"] <= r["center"] <= r["any"] <= r["marks"]
        assert r["both"] <= rows[skip, scope, "bits", pct]["center"]
        assert float(r["random"]) < r["marks"]
    positions = table(
        "med-position",
        "pct scope subgroup",
        product(BUDGETS, ("all", "high"), ("all", "inner", "10s")),
    )
    for (pct, scope, subgroup), r in positions.items():
        assert 0 <= r["bits"] <= r["marks"] and 0 <= r["count"] <= r["marks"]
        if subgroup == "all":
            bit = rows[0, scope, "bits", pct]
            assert r["marks"] == bit["marks"] and r["bits"] == bit["center"]
            assert r["count"] == max(rows[0, scope, m, pct]["center"] for m in BASELINES)
            assert abs(float(r["expected"]) - float(bit["random"])) <= 0.00051
    for scope, subgroup, key in (
        ("all", "all", (3555, 1577, 1557)),
        ("all", "inner", (2199, 963, 968)),
        ("high", "inner", (758, 404, 451)),
    ):
        row = positions[10, scope, subgroup]
        assert (row["marks"], row["bits"], row["count"]) == key
    print("Mediterranean comparison verified, including the loss of the lead inside songs")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable consistency checks.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--payload", type=Path, help="Local copy of pressure.dat")
    args = parser.parse_args()
    data = grades()
    compare(data)
    sensitivity(data)
    development()
    mediterranean()
    sizes = {channel: storage(channel) for channel in CHANNELS}
    digest = timings()
    if args.payload:
        pressure(args.payload, sizes["CDH"], digest)
