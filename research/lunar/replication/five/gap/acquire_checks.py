"""Retrieve the validation channels at the locked times."""

import argparse
import csv
import hashlib
import shutil
import subprocess
import time
from datetime import datetime, timedelta

from acquire_gap import HERE, RAW, URL, request


def segment(day, anchor):
    # Centre on the prediction when possible, keeping 8 h inside the UTC day.
    return min(max(int(anchor) - 14400, 0), 57600)


def path(stage, day, offset=0):
    return RAW / f"{stage}-{day}-{offset}.mseed"


def short(day, offset, target):
    begin = day + timedelta(seconds=offset)
    end = begin + timedelta(hours=8) - timedelta(milliseconds=1)
    url = (f"{URL}&sta=S14,S15,S16&cha=SHZ,ATT&starttime={begin.isoformat()}"
           f"&endtime={end.isoformat(timespec='milliseconds')}&format=miniseed")
    temp = target.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--retry", "3", "--retry-all-errors",
                    "--max-time", "135", "-o", str(temp), url], check=True)
    if temp.stat().st_size % 4096:
        raise ValueError(f"Incomplete short-period file at {begin}")
    temp.replace(target)


def targets(stage):
    if stage == "reference":
        with (HERE.parent/"offsets.csv").open() as stream:
            for row in csv.DictReader(stream):
                day, anchor = row["event"][:8], float(row["aligned_s"])
                yield day, segment(day, anchor)
    else:
        with (HERE/"challenge.csv").open() as stream:
            for row in csv.DictReader(stream):
                yield row["day"], 0 if stage == "long" else segment(row["day"], float(row["anchor_s"]))


def acquire(stage, collect):
    RAW.mkdir(exist_ok=True)
    lines = []
    for day, offset in dict.fromkeys(targets(stage)):
        dest = path(stage, day, offset)
        date = datetime.strptime(day, "%Y-%j")
        if not dest.exists():
            if shutil.disk_usage(HERE).free < 2_500_000_000:
                raise RuntimeError("Low disk space")
            time.sleep(.5)
            if stage == "long":
                request(date.date(), date.date(), "S12,S14,S15,S16", "MH1,MH2,MHZ,ATT", dest)
            else:
                short(date, offset, dest)
        print(dest.name, dest.stat().st_size, flush=True)
        lines.append(f"{hashlib.sha256(dest.read_bytes()).hexdigest()}  {dest.name}\n")
    spec = HERE / (stage+".sha256")
    if collect:
        spec.write_text("".join(lines))
    elif spec.read_text() != "".join(lines):
        raise ValueError(f"Archive differs from {spec.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("long", "short", "reference"))
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    acquire(args.stage, args.collect)
