"""Match screened hourly band powers with simultaneous heat-flow bridge differences."""

from datetime import datetime
from hashlib import sha256

import numpy as np
from between_read import regular_blocks
from clock_io import HERE, day, rows, save
from obspy import UTCDateTime, read
from spectrum import AWAY, BAND, HZ, spectrum
from thermal_band import TABLES, near

BRIDGES = {
    "TG11": ("a15p1f1", 0.49, TABLES["a15p1f1"][0]),
    "TG22": ("a15p2f2", 0.48, TABLES["a15p2f2"][0]),
    "TG12": ("a15p1f2", 0.48, "57eecf851a1259bb72a889850fee11fb43b8b7bf8a48671ae3737446907497f0"),
}


def gradients():
    for name, (table, separation, digest) in BRIDGES.items():
        path = HERE / ".raw" / f"{table}_split.tab"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{table} changed")
        raw = [r for r in rows(path) if int(r["flags"]) == 0]
        t = np.array([day(r["Time"]) for r in raw])
        # Split files give temperatures at both ends, avoiding changes in dT sign convention.
        difference = np.array([float(r[name + "B"]) - float(r[name + "A"]) for r in raw])
        order = np.argsort(t)
        yield name, t[order], difference[order] / separation


def cadence():
    path = HERE / ".raw" / "a15p1f2_split.tab"
    t = np.sort([day(r["Time"]) for r in rows(path)])
    for r in rows("midnights.csv"):
        if r["utc"] >= "1975":
            continue
        # The outermost survey hours reach five days plus 33 hours from midnight.
        window = t[abs(t - day(r["utc"])) < 6.375]
        gaps = np.diff(window) * 1440
        yield [r["utc"], len(window), int((gaps <= 10).sum())]


def measure(r):
    t = datetime.fromisoformat(r["center"])
    d = abs(float(r["offset"]))
    cache = HERE / ".raw"
    if d in (3, 3.5, 4, 4.5):
        path = cache / "clock" / f"{t:%Y-%j-%H}.mseed"
    else:
        path = cache / ("drop" if d == 5 else "") / f"{t:%Y-%j}.mseed"
    if sha256(path.read_bytes()).hexdigest() != r["sha256"]:
        raise ValueError(f"{path.name} changed")
    if not path.stat().st_size:
        return None
    center = UTCDateTime(t)
    stream = read(str(path), format="MSEED").slice(center - 1800, center + 1800, nearest_sample=False)
    if any((tr.id, tr.stats.sampling_rate) != ("XA.S15..SHZ", 53) for tr in stream):
        raise ValueError(path.name)
    parts = list(regular_blocks(stream))
    n = sum(len(delta) for delta, _ in parts)
    if n < 180:
        return None
    p = spectrum(*(np.vstack(part) for part in zip(*parts, strict=True)))
    high = HZ >= 10
    return n, p[BAND].sum(), p[high].sum(), p[BAND & AWAY].sum() / p[high & AWAY].sum()


def observations():
    far = {
        r["center"]: int(min(float(r["motor_distance_h"]), float(r["thermal_distance_h"])) > 12)
        for r in rows("crossover_control_hours.csv")
    }
    previous = {r["center"]: float(r["ratio"]) for r in rows("thermal_band_hours.csv")}
    hours = sorted(
        (
            r
            for r in rows("minute.csv") + rows("dial.csv")
            if r["method"] == "hour" and r["midnight"] < "1975-07"
        ),
        key=lambda r: r["center"],
    )
    data = []
    for r in hours:
        values = measure(r)
        if values is None:
            continue
        center = r["center"]
        if center in previous and abs(values[1] / values[2] - previous[center]) > 1e-7:
            raise ValueError(f"Different band ratio at {center}")
        data.append([r["midnight"], center, 24 * float(r["offset"]), *values, far[center]])
    for name, t, g in gradients():
        for r in data:
            estimates = [near(t, g, day(r[1]) + h / 24) for h in (-30, -6, 6, 30)]
            if np.isfinite(estimates).all():
                yield [name, *r, *estimates]


if __name__ == "__main__":
    save(
        "gradient_hours.csv",
        "bridge midnight center hours blocks mid high away_ratio outside12 pre30 pre6 post6 post30",
        observations(),
    )
    save("gradient_cadence.csv", "midnight readings fast_intervals", cadence())
