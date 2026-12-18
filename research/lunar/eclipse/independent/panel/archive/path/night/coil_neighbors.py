"""Measure the background just outside the two calibration steps in each accepted pair."""

import itertools
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256

import numpy as np
from between_read import regular_blocks
from clock_io import HERE, rows, save
from obspy import UTCDateTime, read
from raw import URL
from spectrum import BAND, HZ, spectrum

CACHE = HERE / ".raw" / "flanks"


def recording(a, b):
    path = CACHE / f"{a:%Y-%j-%H%M%S}.mseed"
    if not path.exists():
        start = (a - timedelta(minutes=11)).isoformat()
        stop = (b + timedelta(minutes=11)).isoformat()
        tmp = path.with_suffix(".part")
        url = f"{URL}&starttime={start}&endtime={stop}&format=miniseed"
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--max-filesize",
                "500000",
                "--max-time",
                "60",
                "--retry",
                "3",
                url,
                "-o",
                tmp,
            ],
            check=True,
        )
        if not tmp.stat().st_size or tmp.stat().st_size % 4096:
            raise ValueError(f"Incomplete data for {path.name}")
        tmp.replace(path)
    stream = read(str(path), format="MSEED").sort()
    if any(t.id != "XA.S15..SHZ" or t.stats.sampling_rate != 53 for t in stream):
        raise ValueError(path.name)
    if any(t.stats.endtime >= u.stats.starttime for t, u in itertools.pairwise(stream)):
        raise ValueError(f"Overlapping records for {path.name}")
    return stream, sha256(path.read_bytes()).hexdigest()


def measure(stream, start):
    pairs = list(regular_blocks(stream.slice(start, start + 600, nearest_sample=False)))
    n = sum(len(d) for d, _ in pairs)
    if n < 30:
        return [n, "", ""]
    p = spectrum(*(np.vstack(part) for part in zip(*pairs, strict=True)))
    return [n, p[BAND].sum(), p[HZ >= 10].sum()]


def read_pair(row):
    a, b = [datetime.fromisoformat(row[k]) for k in ("first", "second")]
    stream, digest = recording(a, b)
    pre = measure(stream, UTCDateTime(a) - 660)
    post = measure(stream, UTCDateTime(b) + 60)
    return [row["midnight"], row["first"], row["second"], *pre, *post, digest]


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True, parents=True)
    pairs = [r for r in rows("coil_steps.csv") if r["status"] == "ok"]
    if len(pairs) != 315:
        raise ValueError("Unexpected calibration set")
    with ThreadPoolExecutor(max_workers=4) as pool:
        save(
            "coil_neighbors.csv",
            "midnight first second n_pre mid_pre high_pre n_post mid_post high_post sha256",
            pool.map(read_pair, pairs),
        )
