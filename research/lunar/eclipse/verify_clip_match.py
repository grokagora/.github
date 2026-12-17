"""Verify clip assignments independently using branch and bound on the released envelopes."""

import csv
import gzip
import math
import struct
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent


def clips(rows, site, offset, signal):
    result = {}
    for row in rows:
        day = row["date"]
        if row["site"] != site or int(row["blocks"]) < 1080:
            continue
        data = [float(row[f"x{i}"]) if row[f"x{i}"] else None for i in range(144)]
        if signal == "bit":
            threshold = median(v for v in data if v is not None)
            data = [int(v > threshold) if v is not None else None for v in data]
        if signal == "raw":
            data = [
                struct.unpack("<f", struct.pack("<f", math.exp(v)))[0]
                if v is not None
                else None
                for v in data
            ]
        start = 36 + offset // 5
        clip = data[start : start + 72]
        if clip.count(None) <= 18:
            result[day] = clip
    return result


def candidates(left, right):
    for a, xs in left.items():
        for b, ys in right.items():
            n = x = y = xx = yy = xy = 0
            for u, v in zip(xs, ys):
                if u is None or v is None:
                    continue
                n += 1
                x += u
                y += v
                xx += u * u
                yy += v * v
                xy += u * v
            scale = (n * xx - x * x) * (n * yy - y * y)
            if n >= 54 and scale > 0:
                yield (n * xy - x * y) / math.sqrt(scale), a, b


def best_two(edges):
    edges.sort(reverse=True)
    top = []

    def search(first, total, pairs, left, right):
        need = 5 - len(pairs)
        if need == 0:
            top.append((total / 5, sorted(pairs)))
            top.sort(reverse=True)
            # Binary envelopes can give several assignments the same second-best score.
            while len(top) > 2 and top[-1][0] < top[1][0] - 1e-12:
                top.pop()
            return
        for i in range(first, len(edges) - need + 1):
            # Ignoring collisions gives an upper bound on this branch and all later ones.
            if (
                len(top) >= 2
                and total + sum(e[0] for e in edges[i : i + need])
                < top[1][0] * 5 - 1e-12
            ):
                return
            score, a, b = edges[i]
            if a not in left and b not in right:
                search(i + 1, total + score, pairs + [(a, b)], left | {a}, right | {b})

    search(0, 0, [], set(), set())
    return top


def verify(inputs, targets, test):
    left = clips(inputs, "14", 0, test["signal"])
    right = clips(inputs, "16", int(test["offset"]), test["signal"])
    edges = list(candidates(left, right))
    (best, pairs), *runners = best_two(edges)
    alternatives = {" ".join(f"{a}/{b}" for a, b in other) for _, other in runners}
    if test["alternative"] not in alternatives:
        raise ValueError(f"Check second-best assignment at offset {test['offset']}")
    expected = {
        "minutes": "5",
        "left": str(len(left)),
        "right": str(len(right)),
        "eligible": str(len(edges)),
        "mean": f"{best:.8f}",
        "next": f"{runners[0][0]:.8f}",
        "hits": str(sum(a == b and a in targets for a, b in pairs)),
        "pairs": " ".join(f"{a}/{b}" for a, b in pairs),
    }
    for key, value in expected.items():
        if test[key] != value:
            raise ValueError(
                f"Check {key} for {test['signal']} at offset {test['offset']}"
            )
    print(test["signal"], test["offset"], len(edges), "candidate pairs verified")


if __name__ == "__main__":
    with gzip.open(HERE / "transit-input.csv.gz", "rt") as fp:
        data = [
            r
            for r in csv.DictReader(fp)
            if r["date"] >= "1972-04-22"
            and r["method"] == "band"
            and r["site"] in {"14", "16"}
        ]
    if len(data) != 136 or len({(r["date"], r["site"]) for r in data}) != 136:
        raise ValueError("Expected 68 full-moon clips per site")
    with (HERE / "geometry/contacts.csv").open() as fp:
        contacts = {
            (r["date"], r["station"])
            for r in csv.DictReader(fp)
            if r["deployed"] == "1" and r["full_in_utc"]
        }
    dates = {d for d, s in contacts if s == "S14" and (d, "S16") in contacts}
    with (HERE / "clip_match.csv").open() as fp:
        tests = list(csv.DictReader(fp))
    settings = [(str(d), "log") for d in (-15, 0, 5, 10, 15, 20, 25)] + [
        ("15", "raw"),
        ("15", "bit"),
    ]
    if [(r["offset"], r["signal"]) for r in tests] != settings:
        raise ValueError("Unexpected clip matching trials")
    for run in tests:
        verify(data, dates, run)
