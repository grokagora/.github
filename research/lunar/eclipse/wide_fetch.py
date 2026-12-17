"""Cache the 72-hour test records without scoring them."""

import argparse
import hashlib
import shutil
import subprocess
import time
from datetime import timedelta

from fetch import CACHE, HERE, URL, moons


def begin(t):
    seed = hashlib.sha256(t.date().isoformat().encode("ascii")).digest()
    return t - timedelta(minutes=720 + int.from_bytes(seed, "big") % 2881)


def path(t):
    return CACHE / f"wide-{t:%Y-%j}.mseed"


def acquire(t):
    dest = path(t)
    if not dest.exists():
        if shutil.disk_usage(CACHE).free < 3_000_000_000:
            raise OSError("Low disk space")
        lo = begin(t) - timedelta(minutes=2)
        hi = begin(t) + timedelta(hours=72, minutes=2)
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
                "180",
                "-o",
                str(partial),
                url,
            ],
            check=True,
        )
        if partial.stat().st_size % 4096:
            raise ValueError(f"Incomplete record for {t}")
        partial.replace(dest)
        time.sleep(0.5)
    return hashlib.sha256(dest.read_bytes()).hexdigest() + "  " + dest.name + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    CACHE.mkdir(exist_ok=True)
    spec = HERE / "wide.sha256"
    lines = []
    for t, _ in moons("test"):
        lines.append(acquire(t))
        print(path(t).name, path(t).stat().st_size, flush=True)
    if args.collect:
        spec.write_text("".join(lines))
    elif spec.read_text() != "".join(lines):
        raise ValueError("Check wide.sha256")
