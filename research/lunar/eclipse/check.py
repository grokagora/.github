"""Audit all rankings, dates, timing residuals and public curves without waveform dependencies."""

import csv
import hashlib
import json
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
LOCKS = {
    "lags.csv": "3d93566a9f9c002f5e6406d44fc7e9e6054fde4717d509a607c7b704071184f2",
    "protocol.md": "c80e3b2424e6321e270e883003fb1e28982ab8ec0a52df4c6e0a7feb878d18ce",
    "forecast.md": "b2cdf3b043f5f2f678ecd9cf13164bbe3e2af4b7da0b446c5982fd8300556724",
    "extended.md": "c70abd4bdb03ad24c24282db0da3b96faa72fd8aafcc21b2751195683d39001f",
    "rules.json": "43422b91e3ae571c3ec70cf687e532af38b50ecc0fa9ae22878027bd11006542",
    "heat-test.md": "0bbbe40349701b512dabcef639407cb4a763142d98aa331cbb090983be0c868d",
    "dates.json": "692f21b29ea1701142174929e1e9d23fdbea3eef782db0d35d953dd06e3f99c7",
}
SITES = ("s14", "s15", "s16")
READERS = ("search", "adjacent", "uniform")
JUNE = "1974-06-04"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(name):
    with (HERE / (name + ".csv")).open() as source:
        return list(csv.DictReader(source))


def group(name, *fields):
    result = defaultdict(list)
    for r in table(name):
        result[tuple(r[f] for f in fields)].append(r)
    return result


def pooled(row, rule):
    values = [float(row[s]) for s in SITES if row[s]]
    if not values:
        return -2
    if rule["pool"] == "median":
        return median(values)
    return sum(values) / len(values) if rule["pool"] == "mean" else max(values)


def scores(part, dates, rules, public):
    eligible = defaultdict(set)
    for r in table(part + "_coverage"):
        ok = min(int(r["inner"]), int(r["outer"])) >= 1080
        require(int(r["eligible"]) == ok, r)
        if ok:
            eligible[r["day"]].add("s" + r["station"])
    site = group(part + "_sites", "method", "day")
    rankings = group(part + "_ranks", "method")
    expected = {
        "band": [1, 3, 4],
        "energy": [1, 3, 5],
        "search": [1, 2, 3],
        "adjacent": [1, 2, 3],
        "uniform": [1, 3, 8],
        "catalog": [2, 3, 4],
    }
    require(set(rankings) == {(key,) for key in expected}, part)
    for (name,), rows in rankings.items():
        require(len(rows) == len(dates) and set(r["day"] for r in rows) == set(dates), name)
        order = sorted(
            rows,
            key=lambda r: (
                int(r["stations"]) < (2 if part == "test" else 1),
                -float(r["score"]),
                r["day"],
            ),
        )
        for i, r in enumerate(order, 1):
            day = r["day"]
            require(i == int(r["rank"]) and r["kind"] == dates[day]["kind"], r)
            require(len(eligible[day]) == int(r["stations"]), r)
            if name in rules:
                (record,) = site[name, day]
                require({s for s in SITES if record[s]} == eligible[day], record)
                require(abs(pooled(record, rules[name]) - float(r["score"])) < 1.1e-8, r)
            if part == "test":
                require(public[day]["ranks"][name] == i, r)
        if part == "test":
            require([int(r["rank"]) for r in rows if r["kind"] == "T"] == expected[name], name)
    if part == "test":
        require(
            sum(map(len, eligible.values())) == 136 and min(map(len, eligible.values())) == 2, part
        )
        for day, item in public.items():
            require(
                item["almanac"] == dates[day]["full_moon_ut"]
                and item["maximum"] == dates[day]["maximum"],
                day,
            )
            require(item["kind"] == dates[day]["kind"], day)
            (record,) = site["search", day]
            for station, curve in item["curves"].items():
                a = median(
                    v for i, v in enumerate(curve) if i in (7, 8, 9, 14, 15, 16) and v is not None
                )
                b = median(v for i, v in enumerate(curve) if (i < 6 or i >= 18) and v is not None)
                require(abs((a - b) / (a + b + 1e-8) - float(record["s" + station])) < 1e-5, day)


def wide(dates, rules, public):
    sweep = group("sweep", "method", "day")
    require(len(sweep) == 141, "clip count")
    peaks = group("wide", "method")
    for name in READERS:
        ordered = sorted(peaks[name,], key=lambda r: (-float(r["score"]), r["day"]))
        require(len(ordered) == 47 and set(r["day"] for r in ordered) == set(dates), name)
        for rank, r in enumerate(ordered, 1):
            day = r["day"]
            full = datetime.fromisoformat(dates[day]["full_moon_ut"])
            age = 720 + int.from_bytes(hashlib.sha256(day.encode()).digest(), "big") % 2881
            start = full - timedelta(minutes=age)
            require(start.isoformat() == r["begin"] == public[day]["start"], r)
            rows = sweep[name, day]
            require(len(rows) == 121, r)
            item = public[day]["scan"][name]
            for i, row in enumerate(rows):
                n = sum(bool(row[s]) for s in SITES)
                require(i == int(row["slot"]) and n == int(row["sites"]), row)
                expected = pooled(row, rules[name]) if n >= 2 else -2
                require(abs(expected - float(row["score"])) < 1.1e-8, row)
                shown = round(float(row["score"]), 6) if n >= 2 else None
                require(item["scores"][i] == shown, row)
            best = max(rows, key=lambda row: float(row["score"]))
            require(best["score"] == r["score"] and item["rank"] == rank == int(r["rank"]), r)
            require(int(best["slot"]) == int(r["slot"]) == item["slot"], r)
            center = start + timedelta(minutes=360 + 30 * int(best["slot"]))
            require(center.isoformat() == r["center"] and r["kind"] == dates[day]["kind"], r)
            if r["kind"]:
                eclipse = datetime.fromisoformat(dates[day]["maximum"])
                require((center - eclipse).total_seconds() == int(r["error_s"]), r)
                require(
                    (start + timedelta(hours=36) - eclipse).total_seconds() == int(r["midpoint_s"]),
                    r,
                )
    cases = [
        (r["day"], r["rank"], r["error_s"])
        for r in peaks["search",]
        if r["kind"] == "T" or r["day"] == JUNE
    ]
    require(
        cases
        == [
            ("1975-11-18", "1", "514"),
            ("1974-11-29", "2", "218"),
            ("1975-05-25", "3", "959"),
            (JUNE, "8", "2341"),
        ],
        cases,
    )


def sensitivity():
    lags = table("lags")
    require([int(r["lag"]) for r in lags] == list(range(1, 107)), "spacing sweep")
    require(sum(int(r["total_in_three"]) == 3 for r in lags[1:]) == 25, "total eclipse ranks")
    require(sum(int(r["all_four_in_five"]) for r in lags[1:]) == 71, "four target ranks")
    require(lags[51 - 1]["rank_1974-06-04"] == "8", "frozen spacing")
    for name, offset, trials in [("phases", "second", 60), ("stress", "offset", 30)]:
        results = group(name, "method", offset)
        for reader in ("search", "adjacent"):
            maxima = []
            for shift in range(trials):
                rows = results[reader, str(shift)]
                order = sorted(rows, key=lambda r: (-float(r["score"]), r["day"]))
                require(len(set(r["day"] for r in order)) == 47, shift)
                maxima.append(max(i for i, r in enumerate(order, 1) if r["kind"] == "T"))
            counts = (maxima.count(3), sum(x <= 5 for x in maxima))
            expected = {
                "phases": {"search": (19, 56), "adjacent": (41, 60)},
                "stress": {"search": (22, 30), "adjacent": (0, 6)},
            }
            require(counts == expected[name][reader], (name, reader, counts))
    for (method,), rows in group("timing", "method").items():
        require(len(rows) == 7 and all(int(r["traces"]) == 136 for r in rows), method)
        print(
            method,
            *[
                round(median(int(r[k]) for r in rows) / 1e6, 3)
                for k in ("feature_ns", "through_contrast_ns")
            ],
        )


if __name__ == "__main__":
    for name, digest in LOCKS.items():
        require(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name)
    rules = json.loads((HERE / "rules.json").read_text())
    public = {r["day"]: r for r in json.loads((HERE / "dates.json").read_text())}
    dates = {r["full_moon_ut"][:10]: r for r in table("moons")}
    early = {k: r for k, r in dates.items() if "1971-02" <= k < "1974"}
    late = {k: r for k, r in dates.items() if k >= "1974"}
    require(len(early) == 36 and len(late) == 47 and public.keys() == late.keys(), "date partition")
    scores("train", early, rules, public)
    scores("test", late, rules, public)
    wide(late, rules, public)
    sensitivity()
    print("Verified 47 test dates, 17,061 window decisions, local curves and grid shifts")
