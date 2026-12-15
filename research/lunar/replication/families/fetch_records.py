"""Fetch the archived transfer records for the new test dates."""

import argparse
import hashlib
import sys
from pathlib import Path

from design import DAYS

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "transfer"))
import acquire

acquire.CACHE = HERE / ".raw"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--followup", action="store_true")
    args = parser.parse_args()
    acquire.CACHE.mkdir(exist_ok=True)
    group = "followup" if args.followup else "screen"
    spec = HERE / f"{group}.sha256"
    files = []
    for day in (["1977-147"] if args.followup else DAYS):
        path = acquire.fetch(group, day)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        files.append(f"{digest}  {path.name}\n")
        print(day, path.stat().st_size, flush=True)
    if args.collect:
        spec.write_text("".join(files))
    elif spec.read_text() != "".join(files):
        raise SystemExit("Archive check failed")


if __name__ == "__main__":
    main()
