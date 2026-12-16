"""Reconstruct the search subsets, rank decisions and diagnostic summaries offline."""

import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCKS = {
    "protocol.md": "3844578f347ec45f5c3a9be870d05481a0c7e60cce12438b166643c48fef34e7",
    "transfer.md": "af6f4b0875c94188f22f7a68cf630b76f483384912bfba2f63626e781ae18910",
    "selected.csv": "0c9a0a7faf968c9c844fd77828798550e9d4097e854bbc3ab80756461c0a02c4",
    "challenge.csv": "c16bb59092613aa6ed55690c8a16e47427b2481d0076df4879d3a987cabfe2aa",
}
FAMILIES = {"A6", "A7", "A22", "A74"}
SEPT = ("1974-250", "63342.250")
DEC = ("1973-339", "40163.625")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(name):
    with (HERE / f"{name}.csv").open() as source:
        return list(csv.DictReader(source))


def key(row):
    return row["day"], row["anchor_s"]


def grouped(name):
    groups = defaultdict(list)
    for row in table(name):
        groups[key(row)].append(row)
    return groups


def screen():
    for name, digest in LOCKS.items():
        require(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name)
    dates = [(datetime(1972, 4, 29) + timedelta(days=i)).strftime("%Y-%j") for i in range(869)]
    coverage, peaks = table("coverage"), table("peaks")
    require([r["day"] for r in coverage] == dates, "calendar")
    counts = Counter(r["day"] for r in peaks)
    for row in coverage:
        require(0 <= float(row["off_catalog_s"]) <= float(row["valid_s"]) <= 86400, row)
        require(int(row["above"]) >= int(row["retained"]) == counts[row["day"]], row)
    for name, hours in [("valid_s", 17238.67), ("off_catalog_s", 13331.29)]:
        require(round(sum(float(r[name]) for r in coverage) / 3600, 2) == hours, name)
    catalog = []
    for r in table("../../../events"):
        stamp = datetime.strptime(r["event"], "%Y-%j-%H%M")
        catalog.append((stamp, r["event"], r["updated"] + r["cluster"] or "unknown"))
    controls = {(e, f) for t, e, f in catalog if dates[0] <= e[:8] <= dates[-1] and f in FAMILIES}
    logged = table("controls")
    require(len(logged) == len(controls) == 18, "positive controls")
    require(controls == {(r["event"], r["actual"]) for r in logged}, "control labels")
    found = {r["event"] for r in logged if r["matched"] == "1"}
    require(found == {r["event"] for r in peaks if r["pool"] == "known"}, "screen recovery")
    order = lambda r: (-float(r["score"]), r["day"], float(r["anchor_s"]), r["family"])
    require(peaks == sorted(peaks, key=order), "score order")
    slots, selected, rest, times = Counter(), [], [], []
    for row in peaks:
        day, sec = key(row)
        t = datetime.strptime(day, "%Y-%j") + timedelta(seconds=float(sec))
        require(all(abs((t - a).total_seconds()) >= 1800 for a in times), key(row))
        times.append(t)
        a, b, c, d = (
            int(row["sign"]) * float(row[k]) for k in ("early_15", "early_16", "late_15", "late_16")
        )
        require(min(a + b, c + d, a + c, b + d) >= 2 - 1e-6 and float(row["score"]) >= 7, row)
        require(abs((a + b + c + d) / 2 - float(row["score"])) < 2e-6, row)
        distance, event, label = min((abs((t - s).total_seconds()), e, f) for s, e, f in catalog)
        family = row["family"]
        pool = "outside"
        if distance <= 1800:
            require(row["event"] == event and row["actual"] == label, row)
            pool = "nearby"
            if distance <= 180:
                if label == family:
                    pool = "known"
                elif all(f != family or abs((t - s).total_seconds()) > 1800 for s, e, f in catalog):
                    pool = "other"
        require(pool == row["pool"] and family in FAMILIES, row)
        keep = pool == "known" or (pool in {"other", "outside"} and slots[pool, family] < 10)
        (selected if keep else rest).append({"primary": str(int(keep)), **row})
        slots[pool, family] += 1
    require(len(selected) == 54 and len(peaks) == 154, "cohort sizes")
    require(selected + rest == table("challenge"), "frozen challenge")
    require(selected == [{"primary": "1", **r} for r in table("selected")], "original selection")
    return selected + rest


def rank(row, factor, scores):
    if not row["at_least_as_high"]:
        return False
    n, high = int(row["shifts"]), int(row["at_least_as_high"])
    require(0 <= high <= n, row)
    if "tail" in row:
        require(abs((1 + high) / (1 + n) - float(row["tail"])) <= 5.01e-9, row)
    return n >= 10000 and min(float(row[s]) for s in scores) > 0 and (high + 1) * factor <= n + 1


def short(records):
    require(sorted(r["station"] for r in records) == ["14", "15", "16"], "short stations")
    total = 0
    for r in records:
        ok = rank(r, 3840, ["correlation"])
        if r["lag_s"]:
            require(abs(float(r["lag_s"])) <= 0.25 and r["rival"] in FAMILIES - {r["family"]}, r)
        passed = ok and float(r["correlation"]) > float(r["rival_abs"])
        require([r["rank_pass"], r["passes"]] == [str(int(ok)), str(int(passed))], r)
        total += passed
    return total


def decisions(cases):
    ref = grouped("reference")
    require(len(ref) == 14 and sum(map(short, ref.values())) == 41, "leave-one-out tests")
    h, v, s = map(grouped, ("horizontal", "vertical", "short"))
    require(h.keys() == v.keys() == s.keys() == set(map(key, cases)), "follow-up list")
    results = table("decisions")
    for case, result in zip(cases, results, strict=True):
        k = key(case)
        (a,), (b,) = h[k], v[k]
        for r in [a, b, *s[k]]:
            require(all(r[f] == case[f] for f in ("pool", "family", "sign")), r)
        for r, names in [(a, ["s12", "s14"]), (b, ["s12", "s15", "s16"])]:
            for field, factor in [("meets_80", 1600), ("meets_192", 3840)]:
                require(r[field] == str(int(rank(r, factor, names))), r)
        primary = case["primary"] == a["meets_80"] == b["meets_80"] == "1"
        strict = a["meets_192"] == b["meets_192"] == "1"
        sites = short(s[k])
        t = datetime.strptime(k[0], "%Y-%j") + timedelta(seconds=float(k[1]))
        fields = (
            *k,
            t.isoformat(timespec="milliseconds") + "Z",
            case["family"],
            case["pool"],
            case["primary"],
            int(primary),
            int(strict),
            sites,
            int(strict and sites == 3),
        )
        require(list(result.values()) == list(map(str, fields)), result)
    passed = Counter(r["pool"] for r in results if r["primary_pass"] == "1")
    require(passed == {"outside": 11, "other": 2}, "primary outcomes")
    strict = [r for r in results if r["strict_long"] == "1"]
    outside = [r for r in strict if r["pool"] == "outside"]
    require(len(strict) == 25 and len(outside) == 19, "long-period matches")
    require(sum(int(r["short_sites"]) >= 2 for r in outside) == 10, "two short sites")
    require({key(r) for r in outside if int(r["all"])} == {SEPT, DEC}, "all sites")
    require(sum(int(r["all"]) for r in strict) == 3, "catalog overlaps")
    return set(map(key, strict))


def diagnostics(matches):
    components, rivals, overlaps, individual = map(
        grouped, ("components", "rivals", "overlaps", "individual")
    )
    training = {r["event"] for r in table("../offsets")}
    for dataset in (components, rivals, overlaps, individual):
        require(dataset.keys() == matches, "diagnostic coverage")
    for k in matches:
        examples = {r["event"] for r in rivals[k]}
        require(len(examples) == len(rivals[k]) == 166 and not examples & training, k)
        require(len(components[k]) == 19 and len(individual[k]) == 5, k)
        for r in individual[k]:
            rank(r, 3840, ["correlation"])
    for k, expected in [(SEPT, (7, 18, 19, 8, 117.5)), (DEC, (6, 7, 18, 0, 245.375))]:
        best = max(float(r["mean"]) for r in rivals[k] if r["source"] != r["family"])
        own = [float(r["mean"]) for r in rivals[k] if r["source"] == r["family"]]
        clean = sum(float(r["clean_correlation"]) > 0 for r in components[k])
        rails = sum(int(r["rails"]) for r in components[k])
        retained = min(float(r["retained_s"]) for r in components[k])
        require((sum(x > best for x in own), len(own), clean, rails, retained) == expected, k)
        require(not any(int(r["overlap"]) for r in overlaps[k]), k)
    perfect = {k for k in matches if all(r["at_least_as_high"] == "0" for r in individual[k])}
    require(perfect == {SEPT}, perfect)


if __name__ == "__main__":
    diagnostics(decisions(screen()))
    print(
        "869 days, 154 predictions, 25 strict long-period matches, 2 outside with all short sites"
    )
