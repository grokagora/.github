"""Descriptive station-by-station check at the nearest grid time to each eclipse."""

import argparse
import csv
import gzip
import io
from datetime import datetime
from pathlib import Path

from verify_agreement import BEGIN, END, START, STATIONS, STEP, centers

HERE = Path(__file__).parent


def rows():
    with (HERE / "geometry/contacts.csv").open() as fp:
        contacts = {(r["date"], r["station"]): r for r in csv.DictReader(fp)}
    grid = {}
    with (HERE / "moons.csv").open() as fp:
        for record in csv.DictReader(fp):
            if not record["maximum"]:
                continue
            t = datetime.fromisoformat(record["maximum"])
            nearest = t.replace(minute=0, second=0) + STEP * ((t.minute + 15) // 30)
            grid[nearest] = record
    for name, first, last in [("earlier", START, BEGIN), ("halfhours", BEGIN, END)]:
        with gzip.open(HERE / f"{name}.csv.gz", "rt") as fp:
            windows = centers(csv.DictReader(fp), first, last)
            values = {
                t: v
                for t, v in windows
                if t in grid or t - STEP in grid or t + STEP in grid
            }
        for t, event in grid.items():
            if not first <= t < last:
                continue
            for i, site in enumerate(STATIONS):
                info = contacts[event["maximum"][:10], "S" + site]
                scores = (values[t + k * STEP][i] for k in (-1, 0, 1))
                yield (
                    event["maximum"],
                    event["kind"],
                    t.isoformat(timespec="minutes"),
                    site,
                    info["peak_fraction"],
                    int(bool(info["full_in_utc"])),
                    *("" if s is None else f"{s:.8f}" for s in scores),
                )


def run(check):
    data = list(rows())
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        [
            "maximum_ut",
            "global",
            "grid_utc",
            "station",
            "fraction",
            "complete",
            "minus_30m",
            "score",
            "plus_30m",
        ]
    )
    writer.writerows(data)
    path = HERE / "local_shadow.csv"
    if check:
        if path.read_text() != out.getvalue():
            raise ValueError("Check local_shadow.csv")
    else:
        path.write_text(out.getvalue())
    for i, offset in enumerate((-30, 0, 30), 6):
        for label in (0, 1):
            values = [float(r[i]) for r in data if r[5] == label and r[i]]
            print(
                offset,
                "complete" if label else "incomplete",
                sum(v >= 0.18 for v in values),
                "of",
                len(values),
                "above or at threshold",
                min(values),
                max(values),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    run(parser.parse_args().check)
