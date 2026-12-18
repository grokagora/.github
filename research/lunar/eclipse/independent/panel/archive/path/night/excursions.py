"""Audit the local Apollo 15 SHZ one-hour files against dial.csv. Run from night/."""

from datetime import datetime
from hashlib import sha256

import numpy as np
from clock_io import HERE, rows, save
from obspy import UTCDateTime, read

BITS = 2 ** np.arange(5, 10)


def inspect(row):
    t = datetime.fromisoformat(row["center"])
    offset = abs(float(row["offset"]))
    folder = HERE / ".raw"
    if offset in (3, 3.5, 4.5):
        path = folder / "clock" / f"{t:%Y-%j-%H}.mseed"
    else:
        if offset == 5:
            folder /= "drop"
        path = folder / f"{t:%Y-%j}.mseed"
    if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError(f"Bad hash for {path.name}")
    center = UTCDateTime(t)
    stream = read(str(path), format="MSEED").slice(center - 1800, center + 1800, nearest_sample=False)
    for tr in stream:
        if (tr.stats.station, tr.stats.channel, tr.stats.sampling_rate) != ("S15", "SHZ", 53):
            raise ValueError(tr.id)
    a = np.concatenate([tr.data[:-189] for tr in stream])
    b = np.concatenate([tr.data[189:] for tr in stream])
    ok = (a != -1) & (b != -1)
    lag = np.corrcoef(a[ok], b[ok])[0, 1]
    blocks = np.concatenate([tr.data[: len(tr) // 530 * 530].reshape(-1, 530) for tr in stream])
    valid = (blocks[:, 1:] != -1) & (blocks[:, :-1] != -1)
    delta = np.where(valid, np.abs(np.diff(blocks.astype(float))), 0)
    n = valid.sum(1)
    keep = (n >= 390) & (delta.max(1) > 0)
    score = np.median(np.sqrt(np.sum(delta[keep] ** 2, 1) / n[keep]))
    if keep.sum() != int(row["blocks"]) or abs(score - float(row["score"])) > 1e-8:
        raise ValueError(f"Score mismatch for {t}")
    valid, delta = valid[keep], delta[keep]
    left, x, right = blocks[keep, :-2], blocks[keep, 1:-1], blocks[keep, 2:]
    base = (left + right) / 2
    excursion = np.abs(x - base)
    select = valid[:, :-1] & valid[:, 1:] & (np.abs(left - right) <= 4) & (excursion >= 32)
    near = np.min(np.abs(excursion[select, None] - BITS), axis=1) <= 2
    toggle = np.min(np.abs((x[select, None] ^ BITS) - base[select, None]), axis=1) <= 2
    jumps = delta >= 32
    small = valid & ~jumps
    reduced = np.sqrt(np.sum(np.where(small, delta**2, 0), 1) / small.sum(1))
    return [
        row["center"],
        row["offset"],
        row["score"],
        row["correct"],
        keep.sum(),
        np.median(delta[valid]),
        valid.sum(),
        jumps.sum(),
        np.any(jumps, 1).sum(),
        select.sum(),
        near.sum(),
        toggle.sum(),
        round(np.median(reduced), 8),
        round(np.sum(delta[jumps] ** 2) / np.sum(delta**2), 8),
        ok.sum(),
        lag,
    ]


if __name__ == "__main__":
    data = (inspect(r) for r in rows("dial.csv") if r["method"] == "hour" and r["score"])
    save(
        "excursions.csv",
        "center offset score correct blocks median_abs_delta pairs jumps blocks_with_jumps "
        "isolated near_binary xor_consistent rms_below32 squared_fraction lag_pairs r189",
        data,
    )
