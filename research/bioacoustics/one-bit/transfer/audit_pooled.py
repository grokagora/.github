"""Reallocate the October review budget from verified binary scores and count UTC intervals."""

import argparse
import csv
import hashlib
import zlib
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np

INDEX = "330ed1bce49ce4b276f58b0bf5bcb5c484fb905e1affd005e8fe8b92c3807db7"
LABELS = "7cebbc4350e3add6572d1459b5e0edf56948da921d1c384a9ee35a4d0ce069ca"
PREDICTIONS = {
    "clip": "bb5c9d4faf46d2eb43caca58735b6dd5cbb8c8d734efc6ac774a6f65869a6e35",
    "context": "3c96444be4826b39a81ef3a9c8675a3de9faf2acaedb20a7aae520c40ea65b99",
}
FIXED = {
    "bits": "fa43e5d9cda74cb5bda614376dd80fefa4a85a1e96c2becc0f16cd12d347be76",
    "density": "f627869db9384eb4ebeee6774c0f74e58c8f54288884b7d4394ab8bfa2dcff34",
}
CLIP = 5_000_000
HOUR = 720 * CLIP
HOURS = 744
W = 708
QUOTA = {5: 36, 10: 71, 20: 142}


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def hash_of(data):
    return hashlib.sha256(data).hexdigest()


def summarize(signal):
    sums = np.lib.stride_tricks.sliding_window_view(signal, 90, axis=1)[
        :, 11:392:10
    ].sum(axis=-1, dtype=np.int64)
    assert sums.shape[1] == 39
    return 100000 * sums.max(axis=1) + sums.sum(axis=1)


def scores(index, root):
    compressed = index.read_bytes()
    assert hash_of(compressed) == INDEX
    packed = np.frombuffer(zlib.decompress(compressed), dtype=np.uint8).reshape(
        HOURS, 45000
    )
    lag, density = [], []
    for block in np.array_split(packed, 93):
        x = np.unpackbits(block).reshape(-1, 500)
        density.append(summarize(x))
        evidence = np.zeros((len(x), 490), dtype=np.int16)
        for k, wt in enumerate([-1, 2, 2, -1, -2, -1, 1, 1, 0, -1], 1):
            evidence += wt * (x[:, :490] != x[:, k : k + 490])
        lag.append(summarize(evidence))
    values = {"bits": np.concatenate(lag), "density": np.concatenate(density)}
    for name, digest in PREDICTIONS.items():
        values[name] = np.load(root / f"binary_{name}.npy")
        assert hash_of(values[name]) == digest
    return values


def rank(values):
    indexes = np.arange(HOURS * 720).reshape(HOURS, 720)[:, 12:].ravel()
    tie = np.random.default_rng(20261216).permutation(len(indexes))
    ordered = indexes[np.argsort(tie)]
    local = {}
    counts = {}
    for name, v in values.items():
        sorted_ids = ordered[np.argsort(-v[ordered], kind="stable")]
        by_hour = sorted_ids[np.argsort(sorted_ids // 720, kind="stable")].reshape(
            HOURS, W
        )
        assert np.all(by_hour // 720 == np.arange(HOURS)[:, None])
        local[name] = by_hour
        for pct, n in QUOTA.items():
            pooled = sorted_ids[: HOURS * n]
            counts[name, pct] = np.bincount(pooled // 720, minlength=HOURS)
            counts["file", pct] = np.full(HOURS, n)
    for (allocator, pct), quota in counts.items():
        for rule, ids in local.items():
            mask = np.zeros(HOURS * 720, bool)
            mask[ids[np.arange(W) < quota[:, None]]] = True
            assert np.array_equal(mask.reshape(HOURS, 720).sum(1), quota)
            assert not mask.reshape(HOURS, 720)[:, :12].any()
            assert mask.sum() == HOURS * QUOTA[pct]
            if allocator == "file" and rule in FIXED and pct == 10:
                assert hash_of(mask) == FIXED[rule]
            yield (pct, allocator, rule), mask


def references(source):
    assert hash_of(source.read_bytes()) == LABELS
    origin = datetime(2022, 10, 1, tzinfo=UTC)
    unit = timedelta(microseconds=1)
    intervals = set()
    for row in rows(source):
        a, b = (
            (datetime.fromisoformat(row[t + " Time (UTC)"]) - origin) // unit
            for t in ("Begin", "End")
        )
        if a < b and 0 <= a < HOURS * HOUR:
            assert b - a < 60_000_000
            intervals.add((a, b))
    notes = []
    for a, b in sorted(intervals):
        start = a // HOUR * HOUR
        a = max(a, start + 60_000_000)
        b = min(b, start + HOUR)
        if b > a:
            notes.append((a, b))
    assert len(intervals) == 9653 and len(notes) == 9516
    left, right = np.asarray(notes).T
    return left, right


def evaluate(left, right, mask):
    lo = left // CLIP
    hi = (right - 1) // CLIP
    center = (left + right) // (2 * CLIP)
    assert max(hi - lo) == 2
    coverage = np.zeros(len(left), np.int64)
    marked = np.zeros(len(mask), bool)
    for j in range(3):
        which = lo + j
        overlap = np.minimum(right, (which + 1) * CLIP) - np.maximum(left, which * CLIP)
        coverage += np.maximum(0, overlap) * mask[which]
        marked[which[overlap > 0]] = True
    slots = mask.reshape(HOURS, 720).sum(axis=1)
    # Exact expectation with this hourly allocation and otherwise random ordering.
    miss = np.ones(len(lo))
    for j in range(3):
        relevant = lo + j <= hi
        miss[relevant] *= (W - slots[lo[relevant] // 720] - j) / (W - j)
    hits = coverage > 0
    day = lo // (24 * 720)

    def total(v):
        return np.bincount(day, weights=v, minlength=31).astype(np.int64)

    def daily(v):
        return v.reshape(31, -1).sum(axis=1)

    counts = {
        "marks": total(np.ones(len(lo))),
        "selected": daily(mask),
        "any": total(hits),
        "half": total(2 * coverage >= right - left),
        "center": total(mask[center]),
        "complete": total(coverage == right - left),
        "marked_clips": daily(marked & mask),
        "files_used": daily(slots > 0),
        "files_full": daily(slots == W),
    }
    expected = np.bincount(day, weights=1 - miss, minlength=31)
    return counts, expected


def compare(results, table, digests):
    n = 0
    for name, attribute in (("allocation", "counts"), ("allocation-seals", "hash")):
        for r in rows(results / (name + ".csv")):
            if r["scope"] != "october" or r["version"] != "binary":
                continue
            key = int(r["budget"]), r["allocation"], r["ranking"]
            if attribute == "hash":
                assert r["sha256"] == digests[key], key
            else:
                for k, v in table[key].items():
                    assert int(r[k]) == v, (key, k, r[k], v)
            n += 1
    assert n == 36
    print("All 18 published masks and 18 grade rows agree.")


def run(args):
    masks = dict(rank(scores(args.index, args.predictions)))
    assert len(masks) == 60
    left, right = references(args.labels)
    table = {}
    digests = {}
    with args.output.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        for key, mask in masks.items():
            metrics, expected = evaluate(left, right, mask)
            if not table:
                writer.writerow(
                    [
                        "budget",
                        "allocation",
                        "ranking",
                        "day",
                        *metrics,
                        "conditional_random",
                        "sha256",
                    ]
                )
            table[key] = {k: v.sum() for k, v in metrics.items()}
            digests[key] = hash_of(mask)
            writer.writerow(
                [
                    *key,
                    "all",
                    *table[key].values(),
                    f"{expected.sum():.9f}",
                    digests[key],
                ]
            )
            for i in range(31):
                writer.writerow(
                    [
                        *key,
                        i + 1,
                        *(v[i] for v in metrics.values()),
                        f"{expected[i]:.9f}",
                        "",
                    ]
                )
            pct, allocation, ranking = key
            if pct == 10 and (
                allocation == ranking or allocation in ("file", "context")
            ):
                print(
                    allocation,
                    ranking,
                    "any",
                    table[key]["any"],
                    "center",
                    table[key]["center"],
                    "complete",
                    table[key]["complete"],
                    "slots Oct17–21",
                    metrics["selected"][16:21].sum(),
                    "conditional random",
                    round(expected.sum(), 2),
                )
    if args.results:
        compare(args.results, table, digests)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("labels", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--results", type=Path)
    run(parser.parse_args())
