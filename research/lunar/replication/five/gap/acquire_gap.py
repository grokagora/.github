"""Fetch the two discovery stations without downloading any validation channel."""

import argparse
import hashlib
import shutil
import subprocess
import time
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / ".raw"
URL = "https://service.iris.edu/fdsnws/dataselect/1/query?net=XA"
FIRST, LAST = date(1972, 4, 29), date(1974, 9, 14)
SPAN = 6


def batches():
    for k in range(0, (LAST - FIRST).days + 1, SPAN):
        start = FIRST + timedelta(days=k)
        yield start, min(start + timedelta(days=SPAN-1), LAST)


def key(day):
    return day.strftime("%Y-%j")


def request(start, end, stations, channels, target):
    url = (f"{URL}&sta={stations}&cha={channels}&starttime={start}T00:00:00"
           f"&endtime={end}T23:59:59.999&format=miniseed")
    temp = target.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--retry", "3", "--retry-all-errors",
                    "--max-time", "135", "-o", str(temp), url], check=True)
    if temp.stat().st_size % 4096:
        raise ValueError(f"Incomplete record at {start}")
    temp.replace(target)


def retrieve(stage):
    RAW.mkdir(exist_ok=True)
    lines = []
    for start, end in batches():
        target = RAW / f"scan-{key(start)}.mseed"
        if not target.exists():
            if shutil.disk_usage(HERE).free < 3_000_000_000:
                raise RuntimeError("Low disk space")
            time.sleep(.5)
            request(start, end, "S15,S16", "MH1,MH2,ATT", target)
        print(target.name, target.stat().st_size, flush=True)
        lines.append(f"{hashlib.sha256(target.read_bytes()).hexdigest()}  {target.name}\n")
    spec = HERE / "scan.sha256"
    if stage == "collect":
        spec.write_text("".join(lines))
    elif spec.read_text() != "".join(lines):
        raise ValueError("Archive differs from manifest")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    retrieve("collect" if parser.parse_args().collect else "check")
