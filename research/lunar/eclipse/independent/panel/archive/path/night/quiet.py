"""Measure both ends of the ten-second fluctuation distribution around local midnight."""

import argparse
import hashlib
from datetime import datetime, timedelta

import numpy as np
from heat import EPOCH, YEAR
from obspy import UTCDateTime, read
from obspy.core import Stream
from raw import HERE, fetch, fluctuations
from receivers import read as records
from receivers import save

OFFSETS = (-2, 0, 2)
PARTS = {
    "all": ("1971", "1978"),
    "first": ("1971", "1972-04-22"),
    "development": ("1972-04-22", "1975"),
    "later": ("1975", "1978"),
}
COLUMNS = ["utc", "offset_d", "minutes", "screen", "blocks", "p10", "p50", "p90", "ratio", "sha256"]


def measure(row, offset):
    center = datetime.fromisoformat(row["utc"]) + timedelta(days=offset)
    path = fetch(center)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if not offset and digest != row["sha256"]:
        raise ValueError(f"{path.name} changed")
    stream = read(str(path), format="MSEED") if path.stat().st_size else Stream()
    cut = stream.slice(UTCDateTime(center) - 300, UTCDateTime(center) + 300, nearest_sample=False)
    for minutes, traces in ((360, stream), (10, cut)):
        _, original, clean = fluctuations(traces, "S15")
        if not offset and minutes == 360 and round(np.median(original), 9) != float(row["median_rms"]):
            raise ValueError(f"Original score changed for {center}")
        for screen, values in (("clean", clean), ("all", original)):
            result = [""] * 4
            if len(values) >= minutes * 3:
                q = np.quantile(values, [0.1, 0.5, 0.9])
                result = list(np.round([*q, q[2] / q[0]], 9))
            yield [row["utc"], offset, minutes, screen, len(values), *result, digest]


def score(rows, offset, start, end):
    subset = [r for r in rows if r[1] == offset and start <= r[0] < end and r[5] != ""]
    if len(subset) < 4:
        return [len(subset)] + [""] * 8
    delta = np.array(
        [(datetime.fromisoformat(r[0]) - EPOCH).total_seconds() / 86400 + offset for r in subset]
    )
    x = np.cos(2 * np.pi * delta / YEAR)
    y = np.log([r[5:9] for r in subset])
    slope = np.linalg.lstsq(np.column_stack((np.ones(len(x)), x)), y, rcond=None)[0][1]
    return [len(x), *np.round(np.corrcoef(x, y.T)[0, 1:], 6), *np.round(100 * np.expm1(2 * slope), 4)]


def compare(rows):
    for minutes in (360, 10):
        for screen in ("clean", "all"):
            chosen = [r for r in rows if r[2:4] == [minutes, screen] and r[5] != ""]
            common = set.intersection(*[{r[0] for r in chosen if r[1] == j} for j in OFFSETS])
            for group, pool in [("each", chosen), ("shared", [r for r in chosen if r[0] in common])]:
                for label, (start, end) in PARTS.items():
                    for offset in OFFSETS:
                        yield [minutes, screen, group, label, offset, *score(pool, offset, start, end)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    rows = [
        r
        for night in records(HERE / "midnights.csv")
        for offset in OFFSETS
        for r in measure(night, offset)
    ]
    save("quiet.csv", COLUMNS, rows, check)
    names = [f"{label}_{kind}" for kind in ("r", "pct") for label in COLUMNS[5:9]]
    save(
        "quiet_scores.csv",
        ["minutes", "screen", "sample", "period", "offset_d", "n", *names],
        list(compare(rows)),
        check,
    )
