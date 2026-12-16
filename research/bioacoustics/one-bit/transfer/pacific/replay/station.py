"""Reproduce the centered single-sweep source assignment from the paired UTC hours."""

import csv
from argparse import ArgumentParser
from collections import defaultdict
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy import fft, signal, stats

from recordings import INPUTS, PAIR, annotations, rows, waveform


def template():
    t = np.arange(225) / 100
    phase = 2 * np.pi * (30 * t - 7.5 * t * t * 100 / 225)
    atom = signal.windows.tukey(225, 0.5) * np.exp(1j * phase)
    return fft.fft((atom / np.linalg.norm(atom))[::-1].conj(), n=750)


KERNEL = template()
FILTER = signal.butter(3, (15, 27), fs=100, btype="bandpass", output="sos")
GAIN = abs(signal.freqz_sos(FILTER, worN=fft.rfftfreq(1024, 0.01), fs=100)[1])


def energy(x):
    y = fft.irfft(fft.rfft(x, n=1024) * GAIN)[:, :500].reshape(12, 60, 500)
    scale = np.maximum(abs(y[:, :, 10:-10]).mean(axis=(1, 2), keepdims=True), 1e-20)
    power = ((y / scale) ** 2).mean(axis=2).ravel()
    # Twice the midrank minus one keeps the comparisons exact, including ties.
    ranks = np.zeros(720, dtype=np.int64)
    ranks[12:] = 2 * stats.rankdata(power[12:], method="average") - 1
    return ranks


def select(pcm, ties):
    x = pcm.astype(float) / 2**31
    x -= x.mean(axis=1, keepdims=True)
    wave = signal.resample_poly(x, 1, 2, axis=1)
    raw = wave * signal.windows.tukey(500, 0.06)
    z = fft.ifft(fft.fft(raw, n=750) * KERNEL)[:, 112:612]
    power = (abs(z).max(1) ** 2).reshape(12, 60)
    floor = np.maximum(
        np.median(abs(fft.rfft(raw)).reshape(12, -1), axis=1) * 1e-6, 1e-20
    )
    scale = np.maximum(np.median(power, axis=1), floor**2)
    scores = (power / scale[:, None]).ravel()[12:]
    order = np.lexsort((ties, -scores))
    mask = np.zeros(720, bool)
    mask[12 + order[:71]] = True
    return mask, energy(wave), int(scores[order[70]] == scores[order[71]])


def inventory(extra):
    base = rows(INPUTS / "hours.csv")
    excluded = {r["utc"] for r in base if r["valid"] != "1"}
    usable = [r for r in base if r["utc"] not in excluded]
    sites = set(PAIR)
    if extra:
        groups = defaultdict(list)
        for r in rows(extra):
            if r["station"] in PAIR:
                raise ValueError("Additional inventory repeats a source station")
            sites.add(r["station"])
            if r["valid"] == "1":
                groups[r["station"], r["channel"]].append(r)
        for group in groups.values():
            for i, r in enumerate(sorted(group, key=lambda row: row["utc"])):
                usable.append(dict(r, pool=len(group), index=i))
    return usable, sorted(sites)


def queues(args):
    inputs, sites = inventory(args.extra)
    masks = defaultdict(dict)
    draws = {}
    ties = 0
    hashes = []
    for row in inputs:
        n = int(row["pool"])
        if n not in draws:
            draws[n] = (
                np.random.default_rng(20261216).permutation(n * 708).reshape(n, 708)
            )
        pcm = waveform(row, args.cache, args.pcm, args.offline)
        mask, ranks, tied = select(pcm, draws[n][int(row["index"])])
        ties += tied
        h = int(datetime.fromisoformat(row["utc"]).timestamp()) // 3600
        site, c = row["station"], row["channel"]
        digest = sha256(mask).hexdigest()
        if row.get("queue_sha256", digest) != digest or site in masks[c, h]:
            raise ValueError(f"{site} {c} {row['utc']} queue mismatch or duplicate")
        masks[c, h][site] = {"single": mask, "energy": ranks}
        hashes.append(
            {
                "station": site,
                "channel": c,
                "utc": row["utc"],
                "queue_sha256": digest,
                "cutoff_tie": tied,
            }
        )
    print(len(inputs), "verified recordings,", ties, "ties at the hourly cutoff")
    return masks, sites, hashes


def compare(data, names, group, selected, ref, scale):
    scores = {}
    for name in names:
        q = data[name][group["method"]]
        n = int(q[selected].sum())
        b = int(q[ref].sum())
        # Both masks are common across stations. Use integer margins for exact ties.
        scores[name] = (n, b, n * len(ref) - b * len(selected))
    best = max(x[2] for x in scores.values())
    top = max(x[0] for x in scores.values())
    winners = sorted(s for s, x in scores.items() if x[2] == best)
    raw = [s for s, x in scores.items() if x[0] == top]
    for name, (n, b, value) in scores.items():
        rank = 1 + sum(x[2] > value for x in scores.values())
        yield {
            **group,
            "station": name,
            "hits": n / scale,
            "controls": len(ref),
            "control_hits": b / scale,
            "lift": value / (scale * len(ref) * len(selected)),
            "rank": rank,
            "winners": "|".join(winners),
            "source_credit": int(group["source"] in winners) / len(winners),
            "raw_credit": int(group["source"] in raw) / len(raw),
        }


def decisions(args, masks, sites):
    windows = annotations(args.cache, args.offline)
    hourly = defaultdict(set)
    units = defaultdict(set)
    for start, (subset, site, indices) in windows.items():
        h = start // 3600
        hourly[h].update(indices)
        t = datetime.fromtimestamp(start, UTC)
        units[subset, site, "window", t.isoformat(), h].update(indices)
        units[subset, site, "date", t.date().isoformat(), h].update(indices)
    # Each retained date has just one marked hour, so a date pools its distinct bins.
    if len({h // 24 for h in hourly}) != len(hourly):
        raise ValueError("Expected one marked hour per date")
    coverage, results = [], []
    for (subset, source, unit, stamp, h), indices in sorted(units.items()):
        selected = sorted(j for j in indices if j >= 12)
        blocked = {j + d for j in hourly[h] for d in (-1, 0, 1)}
        ref = sorted(set(range(12, 720)) - blocked)
        for c in ("HDH", "HHZ"):
            data = masks[c, h]
            key = {
                "subset": subset,
                "unit": unit,
                "start": stamp,
                "source": source,
                "channel": c,
                "marked": len(selected),
            }
            paired = set(PAIR) <= data.keys()
            coverage.append(
                {**key, "paired": int(paired), "available": " ".join(sorted(data))}
            )
            if not selected or not paired:
                continue
            pools = {"pair": PAIR}
            if args.extra:
                pools["available"] = sorted(data)
                if data.keys() == set(sites):
                    pools["complete"] = sites
            for scope, names in pools.items():
                for method, scale in [("single", 1), ("energy", 1416)]:
                    group = {**key, "scope": scope, "method": method}
                    results.extend(compare(data, names, group, selected, ref, scale))
    return coverage, results


def main(args):
    args.cache.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    masks, sites, hashes = queues(args)
    coverage, results = decisions(args, masks, sites)
    counts = defaultdict(list)
    for r in results:
        if r["source"] == r["station"]:
            group = (r["scope"], r["method"], r["unit"], r["channel"])
            counts[*group, "all", "all"].append(r["source_credit"])
            counts[*group, r["subset"], r["source"]].append(r["source_credit"])
    summary = []
    for key, credits in sorted(counts.items()):
        row = dict(
            zip(
                ("scope", "method", "unit", "channel", "subset", "source"),
                key,
                strict=True,
            )
        )
        summary.append(
            {
                **row,
                "credit": sum(credits),
                "n": len(credits),
                "accuracy": np.mean(credits),
            }
        )
        if key[-1] == "all":
            print(*key[:4], f"{sum(credits):g}/{len(credits)}")
    for name, records in [
        ("queues", hashes),
        ("coverage", coverage),
        ("assignments", results),
        ("summary", summary),
    ]:
        with (args.output / f"{name}.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=records[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--pcm",
        type=Path,
        action="append",
        help="Repeat for each decoded PCM directory",
    )
    parser.add_argument("--extra", type=Path, help="Additional stations' hours.csv")
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Require cached labels and local recordings",
    )
    main(parser.parse_args())
