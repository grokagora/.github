"""Measure the hours in between_predictions.csv from the XA archive."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256

import numpy as np
from clock_io import rows, save
from clock_reading import hour
from obspy import Stream, UTCDateTime, read
from raw import fluctuations
from spectrum import AWAY, BAND, HZ, spectrum


def regular_blocks(clip, station="S15"):
    slots = {"S14": 30, "S15": 28, "S16": 29}[station]
    for tr in clip:
        x = tr.data[: len(tr) // 530 * 530].reshape(-1, 530)
        valid = x != -1
        mask = valid[:, 1:] & valid[:, :-1]
        steps = np.where(mask, np.diff(x.astype(float)), 0)
        peak = np.max(abs(steps), axis=1)
        keep = (
            (mask.sum(1) >= 390)
            & (peak > 0)
            & (peak <= 8)
            & (valid[:, 32:] == valid[:, :-32]).all(1)
            & (valid[:, :32].sum(1) == slots)
            & (mask[:, :32].sum(1) == 2 * slots - 32)
        )
        yield steps[keep], mask[keep]


def measure(row, station="S15", *, cold_check=False):
    center = datetime.fromisoformat(row["center"])
    path = hour(center, station)
    digest = sha256(path.read_bytes()).hexdigest()
    traces = read(str(path), format="MSEED") if path.stat().st_size else Stream()
    t = UTCDateTime(center)
    clip = traces.slice(t - 1800, t + 1800, nearest_sample=False)
    _, original, good = fluctuations(clip, station)
    score = np.median(good) if len(good) >= 180 else ""
    segments = list(regular_blocks(clip, station))
    n = sum(len(d) for d, _ in segments)
    power = [""] * (5 if cold_check else 4)
    if n >= 180:
        d, mask = (np.vstack(v) for v in zip(*segments, strict=True))
        p = spectrum(d, mask)
        high = HZ >= 10
        power = [p[k].sum() for k in (BAND, high, BAND & AWAY, high & AWAY)]
        if cold_check:
            power.append(p[BAND].sum() - p[53:60].sum())
        if min(power) <= 0:
            raise ValueError(f"Nonpositive power for {center}")
    return [
        row["midnight"],
        row["hours"],
        row["center"],
        len(original),
        len(good),
        score,
        n,
        *power,
        digest,
    ]


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        save(
            "between_hours.csv",
            "midnight hours center blocks clean score regular mid high mid_away high_away sha256",
            pool.map(measure, rows("between_predictions.csv")),
        )
