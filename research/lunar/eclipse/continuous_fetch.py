"""Cache the full 1974–77 XA interval in bounded, nonconcurrent requests."""

import argparse
import hashlib
import shutil
import subprocess
import time
from datetime import datetime, timedelta

from fetch import CACHE, HERE, URL

BEGIN = datetime(1974, 1, 1)
END = datetime(1977, 10, 1)
FOLDER = CACHE / "continuous"
MANIFEST = HERE / "continuous.sha256"


def intervals():
    start = BEGIN
    while start < END:
        end = min(start + timedelta(days=6), END)
        yield start, end, FOLDER / f"{start:%Y-%j}.mseed"
        start = end


def digest(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def acquire(start, end, path, stations="S14,S15,S16"):
    if path.exists():
        return
    if shutil.disk_usage(path.parent).free < 10_000_000_000:
        raise OSError("Insufficient space for the remaining waveforms")
    lo = start - timedelta(minutes=2)
    hi = end + timedelta(minutes=2)
    url = (
        f"{URL}&sta={stations}&cha=SHZ,ATT"
        f"&starttime={lo.isoformat()}&endtime={hi.isoformat()}&format=miniseed"
    )
    temp = path.with_suffix(".part")
    for attempt in range(5):
        result = subprocess.run(
            [
                "curl",
                "-sSL",
                "--max-time",
                "300",
                "-o",
                str(temp),
                "-w",
                "%{http_code}:%header{retry-after}",
                url,
            ],
            check=False,
            text=True,
            stdout=subprocess.PIPE,
        )
        status, _, retry = result.stdout.partition(":")
        if result.returncode == 0 and status in {"200", "204"}:
            break
        if status == "429":
            delay = int(retry.strip() or 3600)
            print(f"Service quota reached. Waiting {delay} seconds", flush=True)
            time.sleep(delay + 2)
            continue
        if attempt == 4:
            result.check_returncode()
            raise ValueError(f"{start.date()} returned HTTP {status}")
        time.sleep(2**attempt)
    else:
        raise RuntimeError("Quota unavailable after five waits. Resume when available.")
    if status not in {"200", "204"} or temp.stat().st_size % 4096:
        raise ValueError(f"Incomplete record for {start} ({status})")
    if status == "200" and not temp.stat().st_size:
        raise ValueError(f"Empty file for {start}")
    temp.replace(path)
    time.sleep(0.5)


def run(collect):
    FOLDER.mkdir(exist_ok=True, parents=True)
    records = []
    failures = []
    for start, end, path in intervals():
        try:
            acquire(start, end, path)
        except (ValueError, subprocess.CalledProcessError) as error:
            print(start, error, flush=True)
            failures.append(path.name)
            if len(failures) >= 3:
                raise
            continue
        records.append(f"{digest(path)}  {path.name}\n")
        print(path.name, path.stat().st_size, flush=True)
    if failures:
        raise ValueError(f"Missing files {failures}")
    if collect:
        MANIFEST.write_text("".join(records))
    elif MANIFEST.read_text() != "".join(records):
        raise ValueError("Check continuous.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    run(parser.parse_args().collect)
