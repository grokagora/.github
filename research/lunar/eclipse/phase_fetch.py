"""Pin more background at seven-day offsets, with no overlapping clips."""

import argparse
from datetime import timedelta

from continuous_fetch import CACHE, END, HERE, acquire, digest
from earlier import START
from fetch import moons

FOLDER = CACHE / "phase"
MANIFEST = HERE / "phase.sha256"


def intervals():
    for part in ("train", "test"):
        for t, _ in moons(part):
            if t < START:
                continue
            for days in (-7, 7):
                start = t + timedelta(days=days, hours=-12)
                end = start + timedelta(days=1)
                if start >= START and end <= END:
                    yield t, days, start, end, FOLDER / f"{start:%Y-%j}.mseed"


def fetch(collect):
    FOLDER.mkdir(exist_ok=True, parents=True)
    records = []
    for _, _, start, end, path in intervals():
        acquire(start, end, path, "S14,S16")
        records.append(f"{digest(path)}  {path.name}\n")
        print(path.name, path.stat().st_size, flush=True)
    if collect:
        MANIFEST.write_text("".join(records))
    elif MANIFEST.read_text() != "".join(records):
        raise ValueError("Check phase.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    fetch(parser.parse_args().collect)
