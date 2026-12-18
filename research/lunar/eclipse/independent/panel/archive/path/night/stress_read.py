"""Measure excess power in labeled Apollo 15 windows and the clean midnight spectra."""

import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256

import numpy as np
from clock_io import HERE, rows, save
from event_mask import catalog, timed_blocks
from raw import URL
from spectrum import HZ, spectrum

CACHE = HERE / ".raw" / "stress"
LABELS = [f"hz{i}" for i in range(30, 100, 5)] + ["high"]
PAD = timedelta(minutes=20)
GAP = timedelta(minutes=5)


def select(events):
    dates = [datetime.fromisoformat(r["utc"]) for r in rows("midnights.csv") if r["utc"] < "1975"]
    by_night = defaultdict(lambda: defaultdict(dict))
    for i, (a, b, kind) in enumerate(events):
        if kind not in (1, 2, 5):
            continue
        center = a + (b - a) / 2
        t = min(dates, key=lambda d: abs(center - d))
        if abs(t - center) <= timedelta(days=6):
            by_night[t][kind][i] = center
    for night, groups in sorted(by_night.items()):
        for i, c in sorted(groups[5].items(), key=lambda item: item[1]):
            yield night, i, i
            for k in (1, 2):
                pool = groups[k]
                if pool:
                    j = min(pool, key=lambda idx: (abs(pool[idx] - c), pool[idx]))
                    del pool[j]
                    yield night, i, j


def download(event):
    a, b, _ = event
    path = CACHE / f"{a:%Y-%j-%H%M}-{b:%H%M}.mseed"
    if not path.exists():
        start, stop = (a - PAD).isoformat(), (b + PAD).isoformat()
        url = f"{URL}&starttime={start}&endtime={stop}&format=miniseed"
        part = path.with_suffix(".part")
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--max-filesize",
                "1400000",
                "--max-time",
                "75",
                "--retry",
                "3",
                url,
                "-o",
                part,
            ],
            check=True,
        )
        if part.stat().st_size % 4096:
            raise ValueError(f"Incomplete record {path.name}")
        part.replace(path)
    return path, sha256(path.read_bytes()).hexdigest()


def bands(d, m):
    p = spectrum(d, m)
    return np.array(
        [p[(HZ >= i / 10) & (HZ < (i + 5) / 10)].sum() for i in range(30, 100, 5)] + [p[HZ >= 10].sum()]
    )


def observe(item, events, info):
    night, ref, j = item
    a, b, k = events[j]
    path, digest = info
    intervals = [(a - PAD, a - GAP), (a, b), (b + GAP, b + PAD)]
    nearby = [(l, r) for i, (l, r, _) in enumerate(events) if i != j and r > a - PAD and l < b + PAD]
    overlaps = [sum(l < stop and r > start for l, r in nearby) for start, stop in intervals]
    counts = [0] * 3
    saved = [""] * len(LABELS)
    if path.stat().st_size:
        t, d, m = (np.concatenate(v) for v in zip(*timed_blocks(path, digest, a), strict=True))
        readings = []
        for i, (start, stop) in enumerate(intervals):
            use = (t >= (start - a).total_seconds()) & (t + 10 <= (stop - a).total_seconds())
            counts[i] = use.sum()
            if counts[i] * 20 >= (stop - start).total_seconds():
                readings.append(bands(d[use], m[use]))
        if len(readings) == 3:
            saved = readings[1] - (readings[0] + readings[2]) / 2
    return [
        night.isoformat(),
        events[ref][0].isoformat(),
        a.isoformat(),
        b.isoformat(),
        k,
        *overlaps,
        *counts,
        digest,
        *saved,
    ]


def clean_nights(events):
    reference = {r["utc"]: r for r in rows("event_mask_nights.csv") if r["padding_min"] == "30"}
    for r in rows("midnights.csv"):
        key = r["utc"]
        row = reference.get(key)
        if not row or int(row["blocks"]) < 1080:
            continue
        c = datetime.fromisoformat(key)
        path = HERE / ".raw" / f"{c:%Y-%j}.mseed"
        t, d, m = (np.concatenate(v) for v in zip(*timed_blocks(path, r["sha256"], c), strict=True))
        keep = np.ones(len(t), bool)
        for a, b, _ in events:
            if (a - c).total_seconds() < t.max() + 1810 and (b - c).total_seconds() > t.min() - 1800:
                keep &= (t + 10 <= (a - c).total_seconds() - 1800) | (
                    t >= (b - c).total_seconds() + 1800
                )
        s = bands(d[keep], m[keep])
        if keep.sum() != int(row["blocks"]) or abs(s[:10].sum() - float(row["mid"])) > 1e-8:
            raise ValueError(key)
        yield [key, keep.sum(), row["feb_cos"], *s]


def main():
    events = catalog(HERE / ".raw" / "S15_New_MQ_SP_v2.csv")
    chosen = list(select(events))
    CACHE.mkdir(exist_ok=True, parents=True)
    records = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i, (item, info) in enumerate(
            zip(chosen, pool.map(download, [events[j] for _, _, j in chosen]), strict=True)
        ):
            records.append(observe(item, events, info))
            if i % 50 == 0:
                print(i, len(chosen), flush=True)
    save(
        "stress_events.csv",
        "midnight target start end type pre_overlap overlap post_overlap pre event post sha256 "
        + " ".join(LABELS),
        records,
    )
    save("stress_nights.csv", "midnight blocks feb_cos " + " ".join(LABELS), clean_nights(events))


if __name__ == "__main__":
    main()
