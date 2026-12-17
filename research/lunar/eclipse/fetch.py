"""Pin 12-hour short-period recordings, with padding for station clocks."""

import argparse
import csv
import hashlib
import subprocess
import time
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
CACHE = HERE / ".raw"
URL = "https://service.iris.edu/fdsnws/dataselect/1/query?net=XA"
STATIONS = ("14", "15", "16")


def moons(part):
    with (HERE / "moons.csv").open() as source:
        for row in csv.DictReader(source):
            t = datetime.fromisoformat(row["full_moon_ut"])
            if t < datetime(1971, 2, 1):
                continue
            if (t.year < 1974) == (part == "train"):
                yield t, row["kind"]


def path(t):
    return CACHE / f"{t:%Y-%j}.mseed"


def acquire(t):
    dest = path(t)
    if not dest.exists():
        lo = t - timedelta(hours=6, minutes=2)
        hi = t + timedelta(hours=6, minutes=2)
        url = (
            f"{URL}&sta=S14,S15,S16&cha=SHZ,ATT"
            f"&starttime={lo.isoformat()}&endtime={hi.isoformat()}&format=miniseed"
        )
        partial = dest.with_suffix(".part")
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "4",
                "--retry-all-errors",
                "--max-time",
                "120",
                "-o",
                str(partial),
                url,
            ],
            check=True,
        )
        if partial.stat().st_size % 4096:
            raise ValueError(f"Incomplete record for {t}")
        partial.replace(dest)
        time.sleep(0.35)
    return hashlib.sha256(dest.read_bytes()).hexdigest() + "  " + dest.name + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("train", "test"))
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    CACHE.mkdir(exist_ok=True)
    spec = HERE / f"{args.part}.sha256"
    lines = []
    for t, _ in moons(args.part):
        lines.append(acquire(t))
        print(path(t).name, path(t).stat().st_size, flush=True)
    if args.collect:
        spec.write_text("".join(lines))
    elif spec.read_text() != "".join(lines):
        raise ValueError(f"Archive differs from {spec.name}")
