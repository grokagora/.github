"""Fetch the Apollo transfer records in serial batches from the FDSN archive."""

import argparse
import hashlib
import subprocess
import time
from datetime import datetime
from pathlib import Path

from dates import DATES

ROOT = Path(__file__).parent
CACHE = ROOT / ".raw" / "iris"
SERVICE = "https://service.iris.edu/fdsnws/dataselect/1/query?net=XA"
GROUPS = {"screen": "S15,S16", "followup": "S12,S14"}


def fetch(group, day):
    path = CACHE / f"{group}-{day}.mseed"
    if not path.exists():
        date = datetime.strptime(day, "%Y-%j").date().isoformat()
        url = (f"{SERVICE}&sta={GROUPS[group]}&cha=MH1,MH2,MHZ,ATT"
               f"&starttime={date}T00:00:00&endtime={date}T23:59:59.999&format=miniseed")
        time.sleep(.5)
        # A regular file lets curl discard any partial body before retrying.
        target = path.with_suffix(".part")
        subprocess.run(["curl", "-fsSL", "--retry", "3", "--retry-all-errors",
                        "--max-time", "75", "--output", str(target), url], check=True)
        if target.stat().st_size % 4096:
            raise ValueError(f"Incomplete MiniSEED record for {day}")
        target.replace(path)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", choices=GROUPS, help="create a manifest from new records")
    args = parser.parse_args()
    CACHE.mkdir(exist_ok=True, parents=True)
    for group in [args.collect] if args.collect else GROUPS:
        files = []
        for day in DATES:
            path = fetch(group, day)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            files.append(f"{digest}  {path.name}\n")
            if args.collect:
                print(group, day, path.stat().st_size, flush=True)
        spec = ROOT / f"{group}.sha256"
        if args.collect:
            spec.write_text("".join(files))
        elif spec.read_text() != "".join(files):
            raise ValueError(f"{group} raw files differ from the pinned archive")


if __name__ == "__main__":
    main()
