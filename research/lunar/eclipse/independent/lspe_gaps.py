"""Cross-check LSPE coverage against original high-rate telemetry on four dates."""

import argparse
import hashlib
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from lspe_wave import moons, save

# MD5 values from the JAXA Exabyte inventory, https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data
URL = "https://data.darts.isas.jaxa.jp/pub/apollo/pse/wths/"
TAPES = {
    "1976-11-06": {
        "wth.3.10": "7f37735e5d20464f76b8f3e20d614557",
        "wth.3.11": "e562c02cd67cfedde924686a95185b98",
    },
    "1977-01-05": {"wth.4.38": "ad015707bdba5d1c27c196b6e0d783b0"},
    "1977-03-05": {
        "wth.6.15": "49278ea8c398c16793c192264348a78c",
        "wth.6.16": "ee03da5a861c10a02fb8c354214ff0aa",
    },
    "1977-04-04": {"wth.7.5": "49459091bc88e37275598ccdcef7b4ee"},
}


def headers(cache, name, digest, year):
    path = cache / name
    source = path if path.exists() else cache / (name + ".part")
    if source != path:
        subprocess.run(
            ["curl", "-fsSL", "--retry", "4", "--max-time", "180", "-o", source, URL + name],
            check=True,
        )
    data = source.read_bytes()
    if hashlib.md5(data).hexdigest() != digest:
        raise ValueError(f"Tape differs from JAXA inventory: {name}")
    if source != path:
        source.replace(path)

    # https://darts.isas.jaxa.jp/missions/apollo/format/Work_H_Format.html
    offset = len(data) % 288
    if (
        data[:2] != b"\x00\x04"
        or offset not in (16, 32)
        or int.from_bytes(data[8:10], "big") != year
    ):
        raise ValueError(f"Unexpected header in {name}")
    words = np.frombuffer(data, dtype=">u8", offset=offset)[::12]
    if not np.all((words >> 21) & 7 == 5):
        raise ValueError(f"Expected Apollo 17 in {name}")
    return words


def coverage(t, words):
    # Tapes count milliseconds from day 001. Several receivers can cover the
    # same interval. A break in one receiver need not leave a gap in the union.
    origin = datetime(t.year - 1, 12, 31)
    clock = ((words >> 28) & (2**35 - 1)).astype(np.int64)
    measured = (words >> 63) == 0
    locked = ((words >> 17) & 1) == 1
    center = int((t - origin).total_seconds() * 1000)
    for hours in (6, 2):
        half = hours * 3600000
        start, stop = center - half, center + half
        within = (clock >= start) & (clock < stop)
        for label, good in (("all", within), ("clock_lock", within & measured & locked)):
            times = np.r_[start, np.sort(clock[good]), stop]
            gaps = np.diff(times)
            k = gaps.argmax()
            boundaries = [origin + timedelta(milliseconds=int(v)) for v in times[k : k + 2]]
            yield [
                t.date(),
                hours,
                label,
                good.sum(),
                gaps[k],
                *(v.isoformat(timespec="milliseconds") for v in boundaries),
            ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    rows = [["moon", "half_width_hours", "frames", "count", "longest_gap_ms", "from_utc", "to_utc"]]
    for t in moons():
        tapes = TAPES.get(t.date().isoformat())
        if tapes:
            data = [headers(args.cache, name, digest, t.year) for name, digest in tapes.items()]
            rows.extend(coverage(t, np.concatenate(data)))
    save("lspe-wave-gaps.csv", rows, args.check)
