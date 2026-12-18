"""Look for similar changes at other Z commands between widely separated X commands."""

import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from itertools import pairwise

import numpy as np
from clock_io import HERE, rows, save
from obspy import Stream, UTCDateTime, read
from raw import URL
from receipts import DIGESTS

CACHE = HERE / ".raw" / "motor"


def groups():
    for source, digest in DIGESTS.items():
        path = HERE / ".raw" / source
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(source)
        times = {6: set(), 8: set()}
        for r in rows(path):
            if r["MAP"] != "1" or r["date_error"] != "-" or r["data_error"] != "-":
                continue
            if r["command"] in ("6", "8"):
                times[int(r["command"])].add(datetime.fromisoformat(r["date"].removesuffix("Z")))
        z = sorted(times[8])
        for a, b in pairwise(sorted(times[6])):
            if not 3600 < (b - a).total_seconds() < 48 * 3600:
                continue
            for t in z:
                if a < t < b:
                    yield source, a, b, t


def score(stream):
    if len(stream) != 1 or len(stream[0]) < 1589:
        return [""] * 6
    x = stream[0].data.astype(float)
    ok = x >= 0
    d = np.diff(x)[ok[1:] & ok[:-1]]
    if len(d) < 1000 or np.ptp(x[ok]) == 0:
        return [len(d), "", "", "", "", ""]

    def lag(n):
        mask = ok[n:] & ok[:-n]
        a, b = x[:-n][mask], x[n:][mask]
        if mask.sum() < 500 or np.ptp(a) == 0 or np.ptp(b) == 0:
            return -1
        return float(np.corrcoef(a, b)[0, 1])

    peak, slots = max((lag(i), i) for i in range(133, 266))
    return [len(d), np.sqrt(np.mean(d**2)), int((ok[189:] & ok[:-189]).sum()), lag(189), slots, peak]


def compare(event):
    source, a, b, t = event
    center = UTCDateTime(t)
    path = CACHE / f"{t:%Y-%j-%H%M%S-%f}.mseed"
    if not path.exists():
        url = f"{URL}&starttime={(center - 40).isoformat()}&endtime={(center + 40).isoformat()}&format=miniseed"
        part = path.with_suffix(".part")
        subprocess.run(
            ["curl", "-fsSL", "--max-time", "60", "--retry", "3", url, "-o", part], check=True
        )
        if part.stat().st_size % 4096:
            raise ValueError(f"Truncated {path.name}")
        part.replace(path)
    stream = read(str(path), format="MSEED") if path.stat().st_size else Stream()
    for tr in stream:
        if (tr.stats.station, tr.stats.channel, tr.stats.sampling_rate) != ("S15", "SHZ", 53):
            raise ValueError(tr.id)
    data = [source, a.isoformat(), b.isoformat(), t.isoformat()]
    for start in (-33, 3):
        part = stream.slice(center + start, center + start + 30, nearest_sample=False)
        data.extend(score(part))
    return [*data, sha256(path.read_bytes()).hexdigest()]


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        save(
            "leveling_controls.csv",
            "source start_x end_x z before_pairs before_rms before_lags before_r189 before_lag before_peak "
            "after_pairs after_rms after_lags after_r189 after_lag after_peak sha256",
            pool.map(compare, groups()),
        )
