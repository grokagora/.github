"""Rebuild the 1972–73 background used to test the three-station threshold."""

import argparse
import gzip
from datetime import datetime, timedelta

from continuous_bins import HEADER, cache
from continuous_fetch import BEGIN, CACHE, HERE, acquire, digest

START = datetime(1972, 4, 22)
FOLDER = CACHE / "earlier"


def collect(check):
    FOLDER.mkdir(exist_ok=True, parents=True)
    records = []
    summaries = [(",".join(HEADER) + "\n").encode()]
    start = START
    while start < BEGIN:
        end = min(start + timedelta(days=6), BEGIN)
        path = FOLDER / f"{start:%Y-%j}.mseed"
        acquire(start, end, path)
        cache(start, end, path)
        print(path.name, path.stat().st_size, flush=True)
        records.append(f"{digest(path)}  {path.name}\n")
        summaries.append(path.with_suffix(".csv").read_bytes())
        start = end
    manifest = HERE / "earlier.sha256"
    target = HERE / "earlier.csv.gz"
    data = b"".join(summaries)
    if check:
        if (
            manifest.read_text() != "".join(records)
            or gzip.decompress(target.read_bytes()) != data
        ):
            raise ValueError("Earlier background changed")
    else:
        manifest.write_text("".join(records))
        target.write_bytes(gzip.compress(data, compresslevel=6, mtime=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    collect(parser.parse_args().check)
