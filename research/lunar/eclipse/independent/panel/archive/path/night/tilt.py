"""Measure horizontal tidal channels on the available normal-format Apollo 15 tapes."""

from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from clock_io import HERE, day, rows, save
from crossover_control import HEATER, MOTORS, distances, receipts
from receivers import by_receiver, frames, pooled

OUT = Path(__file__).resolve().parent


def scan_data(root, src):
    checked = frames(root, src)
    # PSE packs 33, 34, 35 together. Retain the original odd-frame thermometer as a cross-check.
    path = root / Path(src["file"]).name
    data = np.frombuffer(path.read_bytes(), ">u2").reshape(-1, 9728)
    flags = ((data[:, 7, None] >> np.arange(3)) & 1).flatten()
    words = data[:, 8:].copy().view(">u4").reshape(-1, 18)
    date = datetime.fromisoformat(src["utc"])
    center = round((date - datetime(date.year - 1, 12, 31)).total_seconds() * 1000)
    ms = ((words[:, 0].astype(np.int64) << 4) | (words[:, 1] >> 28)) - center
    good = (np.repeat(flags, 90) == 0) & (((words[:, 1] >> 18) & 63) == 0)
    good &= (words[:, 0] >> 31 == 0) & (ms >= -10800000) & (ms < 10800000)
    good &= ((words[:, 1] >> 17) & 1 == 1) & (words[:, 2] >> 8 == 0xE241D9)
    if not np.array_equal(ms[good], checked[:, 0]) or not np.array_equal(
        words[good, 10] >> 22, checked[:, 3]
    ):
        raise ValueError(path.name)
    return np.column_stack([checked, words[good, 10] & 1023])


def summarize(data):
    groups = list(by_receiver(data[:, :-1]))
    retained = pooled(groups)
    chunks = []
    for rx, group in groups:
        t = group[np.isin(group[:, 0], retained[:, 0]), 0]
        seq = np.unique(data[data[:, 1] == int(rx)], axis=0)
        block = seq[np.searchsorted(seq[:, 0], t)[:, None] + np.arange(90)]
        if not (block[:, :, 2] >> 1 == np.arange(1, 91) % 90).all():
            raise ValueError("Check sequence")
        med = np.median(block[:, 1::2][:, :, [-1, 4]], axis=1)
        temp = np.median(block[:, ::2, 4], axis=1)
        chunks.append(np.column_stack([t, med, temp]))
    a = np.vstack(chunks)
    early = a[a[:, 0] < -7200000, 1:]
    late = a[a[:, 0] >= 7200000, 1:]
    med = np.median(a[:, 1:], 0)
    span = np.median(late, 0) - np.median(early, 0) if min(len(early), len(late)) >= 10 else [""] * 3
    return [len(a), len(early), len(late), *med, *span]


def readings():
    tapes = defaultdict(list)
    for r in rows("thermal.csv") + rows("gain_tapes.csv"):
        if r["file"].startswith("p15s/"):
            tapes[r["utc"]].append(r)
    commands = receipts()
    times = np.array([day(t) for t in tapes])
    radius = distances(commands, HEATER | MOTORS, times)
    modes = {r["utc"]: r for r in rows("heater.csv")}
    power = {r["utc"]: float(r["ratio"]) for r in rows("power_dates.csv") if r["screen"] == "all"}
    for (t, sources), distance in zip(tapes.items(), radius, strict=True):
        data = np.vstack([scan_data(HERE.parents[3] / ".raw", r) for r in sources])
        out = summarize(data)
        mode = modes[t]
        if out[0] != int(mode["scans"]) or out[5] != float(mode["dl07"]):
            raise ValueError(t)
        yield [t, power[t], distance, int(mode["auto_on"]) == out[0], *out]


if __name__ == "__main__":
    save(OUT / "tilt.csv", "utc ratio command_h auto scans start end x y temp dx dy dtemp", readings())
