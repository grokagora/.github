"""Measure Hadley spectra in fixed eclipse hours and adjacent lunations."""

import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

import numpy as np
from between_read import regular_blocks
from clock_io import rows, save
from obspy import Stream, UTCDateTime, read
from raw import URL
from spectrum import AWAY, BAND, HZ, spectrum

OUT = Path(__file__).resolve().parent
CACHE = OUT / ".raw" / "shadow"
PHASES = ("before", "ingress", "peak", "egress", "after")


def recording(r):
    path = CACHE / f"{r['date']}-{r['side']}.mseed"
    if not path.exists():
        a = (datetime.fromisoformat(r["before"]) - timedelta(minutes=30)).isoformat()
        b = (datetime.fromisoformat(r["after"]) + timedelta(minutes=30)).isoformat()
        tmp = path.with_suffix(".part")
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "3",
                "--max-filesize",
                "4000000",
                "--max-time",
                "75",
                f"{URL}&starttime={a}&endtime={b}&format=miniseed",
                "-o",
                tmp,
            ],
            check=True,
        )
        if tmp.stat().st_size % 4096:
            raise ValueError(f"Incomplete recording {path.name}")
        tmp.replace(path)
    stream = read(str(path), format="MSEED").sort() if path.stat().st_size else Stream()
    if any(t.id != "XA.S15..SHZ" or t.stats.sampling_rate != 53 for t in stream):
        raise ValueError(path.name)
    for t, u in pairwise(stream):
        if t.stats.endtime >= u.stats.starttime:
            if t.stats.endtime - u.stats.starttime > 2:
                raise ValueError(f"Long overlap in {path.name}")
            lo, hi = u.stats.starttime, t.stats.endtime
            t.trim(endtime=lo - 0.02, nearest_sample=False)
            u.trim(starttime=hi + 0.02, nearest_sample=False)
    return stream, sha256(path.read_bytes()).hexdigest()


def measure(stream, t):
    parts = list(regular_blocks(stream.slice(t - 1800, t + 1800, nearest_sample=False)))
    count = sum(len(d) for d, _ in parts)
    if count < 180:
        return [count, *[""] * 6]
    d, mask = (np.vstack(z) for z in zip(*parts, strict=True))
    power = spectrum(d, mask)
    quiet = np.argsort(np.sum(d * d, axis=1) / np.sum(mask, axis=1), kind="stable")[: count // 2]
    half = spectrum(d[quiet], mask[quiet])
    high = HZ >= 10
    bands = [power[k].sum() for k in (BAND, high, BAND & AWAY, high & AWAY)]
    bands.extend([half[BAND].sum(), half[high].sum()])
    if min(bands) <= 0:
        raise ValueError(t)
    return [count, *bands]


def clip(r):
    stream, digest = recording(r)
    return [
        [r["date"], r["side"], phase, r[phase], *measure(stream, UTCDateTime(r[phase])), digest]
        for phase in PHASES
        if phase != "peak" or r["full"] == "1"
    ]


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        batches = pool.map(clip, rows(OUT / "shadow_schedule.csv"))
        save(
            OUT / "shadow_bands.csv",
            "date side phase center blocks mid high mid_away high_away mid_quiet high_quiet sha256",
            (item for batch in batches for item in batch),
        )
