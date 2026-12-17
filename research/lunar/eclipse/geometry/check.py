"""Offline cross-checks for eclipse contacts and solar disk fractions."""

import csv
import hashlib
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGESTS = {
    "contacts.csv": "a4bdcfdd9697eaeeb0558f0e25dffcc03bc541929abbfa51fa3c72b395ccf718",
    "curves.csv": "f91d281067efce38921e5e21756eb9db0e0f5dab727fe3049005d892ed17042d",
}
STATIONS = ("S12", "S14", "S15", "S16")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def stamp(value):
    return datetime.fromisoformat(value.rstrip("Z"))


def key(row):
    return row["date"], row["type"], row["station"], row["deployed"]


def check(row, samples):
    label = key(row)
    start, end = samples[0][0], samples[-1][0]
    require(len(samples) == 481 and end-start == timedelta(hours=8), label)
    require(samples[0][1] == samples[-1][1] == 0, label)
    require(all(b[0]-a[0] == timedelta(minutes=1) for a, b in zip(samples, samples[1:])), label)
    values = [x for _, x in samples]
    peak = float(row["peak_fraction"])
    require(min(values) >= 0 and max(values) <= peak <= 1, label)
    require(peak - max(values) < 0.0002, label)
    require(bool(row["peak_utc"]) == (peak > 0), label)
    if peak:
        center = stamp(row["peak_utc"])
        require(start < center < end, label)
        before = [x for t, x in samples if t <= center]
        after = [x for t, x in samples if t > center]
        require(before == sorted(before) and after == sorted(after, reverse=True), label)
    for left, right, level in (("first", "last", 0), ("half_in", "half_out", .5),
                               ("full_in", "full_out", 1)):
        lo, hi = row[left+"_utc"], row[right+"_utc"]
        inside = [t for t, v in samples if v >= level and v > 0]
        require(bool(lo) == bool(hi) == bool(inside), label)
        if inside:
            require(stamp(lo) < center < stamp(hi), label)
            require(abs((inside[0] - stamp(lo)).total_seconds()) <= 60, label)
            require(abs((stamp(hi) - inside[-1]).total_seconds()) <= 60, label)


def main():
    for name, digest in DIGESTS.items():
        require(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name)
    expected = {(r["maximum"][:10], r["kind"], site)
                for r in rows(HERE.parent / "moons.csv") if r["kind"] for site in STATIONS}
    contacts = rows(HERE / "contacts.csv")
    require(len(expected) == len(contacts) == 64 and {key(r)[:3] for r in contacts} == expected, "Cases")
    curves = defaultdict(list)
    for r in rows(HERE / "curves.csv"):
        curves[key(r)].append((stamp(r["utc"]), float(r["fraction"])))
    require(set(curves) == {key(r) for r in contacts}, "Coverage")
    for r in contacts:
        check(r, curves[key(r)])

    total = {(r["date"], r["station"]) for r in contacts if r["full_in_utc"] and r["type"] != "T"}
    require(total == {("1972-07-26", s) for s in STATIONS if s != "S15"} |
                     {("1974-06-04", s) for s in STATIONS}, "Locally total, globally partial")
    august = [r for r in contacts if r["date"] == "1971-08-06" and r["deployed"] == "1"]
    order = [r["station"] for r in sorted(august, key=lambda x: x["half_in_utc"])]
    require(order == ["S12", "S14", "S15"], "August 1971 ingress")


if __name__ == "__main__":
    main()
