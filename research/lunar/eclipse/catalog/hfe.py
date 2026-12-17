"""Reproduce the cable temperature comparison specified in ../heat-test.md."""

import argparse
import csv
import hashlib
import io
import math
import subprocess
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PDS = "https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/data/split"
SOURCES = {
    ("S15", "TC12"): ("a15p1f3", "f0e8150e8b3450998a6a717244b82e2f60623e6dfa9912ae10703247b2b5ef7c"),
    ("S15", "TC22"): ("a15p2f3", "3793c59ef786e411781d11676426030edf6f824b5c94cc49c88e7824cb8dff01"),
    ("S17", "TC11"): ("a17p1f3", "fd2d0cfa8e896e621ff3c66fd316e124d2fa2123de0c961667a5ebf06a201f84"),
    ("S17", "TC21"): ("a17p2f3", "0539ba1ec8dd24fa1ebabbc989531996a1512b95afa19ce044dfd9f17f220b0c"),
}
FIELDS = ("date", "station", "channel", "phase", "full_out_utc", "n", "flagged", "eligible",
          "min_k", "first_utc", "last_utc", "mid_utc", "local_error_s", "global_error_s",
          "delay_error_s", "hit")
DEVELOPMENT = {("1974-06-04", "S15"), ("1974-11-29", "S15")}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def cases():
    root = HERE.parent
    moons = {r["full_moon_ut"][:10]: r for r in read(root / "moons.csv")}
    exits = {}
    for name in ("contacts", "heat"):
        for r in read(root / "geometry" / f"{name}.csv"):
            exits[r["date"], r["station"]] = r["full_out_utc"]
    for day, event in moons.items():
        if day < "1971-08-06" or (event["kind"] != "T" and day != "1974-06-04"):
            continue
        center = datetime.fromisoformat(event["full_moon_ut"] + "Z")
        maximum = datetime.fromisoformat(event["maximum"] + "Z")
        for station, channel in SOURCES:
            if station == "S17" and day < "1972-12-12":
                continue
            contact = datetime.fromisoformat(exits[day, station])
            yield (day, station, channel), (center, maximum, contact)


def extract(cache):
    windows = dict(cases())
    for (station, channel), (source, digest) in SOURCES.items():
        name = f"{source}_split.tab"
        if cache:
            raw = (cache / name).read_bytes()
        else:
            raw = subprocess.check_output(["curl", "-fsSL", "--retry", "3", f"{PDS}/{name}"])
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"Changed NASA table {name}")
        for row in csv.DictReader(io.StringIO(raw.decode("ascii"))):
            value = float(row[channel])
            if not math.isfinite(value) or value <= 0:
                continue
            time = datetime.fromisoformat(row["Time"])
            for key, (center, _, _) in windows.items():
                if key[1:] == (station, channel) and abs(time-center) <= timedelta(hours=4):
                    yield *key, row["Time"], row[channel], row["flags"]


def utc(t):
    return t.isoformat().replace("+00:00", "Z")


def minima(records):
    observations = defaultdict(list)
    for r in records:
        key = r["date"], r["station"], r["channel"]
        observations[key].append((datetime.fromisoformat(r["utc"]), float(r["kelvin"]), int(r["flags"])))
    for key, (_, maximum, contact) in cases():
        rows = observations[key]
        phase = "development" if key[:2] in DEVELOPMENT else "test"
        head = (*key, phase, utc(contact), len(rows), sum(f != 0 for _, _, f in rows))
        if not rows:
            yield (*head, 0, *("",) * 8)
            continue
        dt = [(time-contact).total_seconds() for time, _, _ in rows]
        ok = (any(-600 <= d < 0 for d in dt) and any(0 < d <= 600 for d in dt)
              and min(dt) < -3600 and max(dt) > 3600)
        low = min(value for _, value, _ in rows)
        times = [t for t, value, _ in rows if value == low]
        first, last = min(times), max(times)
        mid = first + (last-first) / 2
        local = (mid-contact).total_seconds()
        global_error = (mid-maximum).total_seconds()
        hit = int(abs(local) <= 600) if ok else ""
        yield (*head, int(ok), low, utc(first), utc(last), utc(mid), local, global_error,
               global_error-4200, hit)


def table(header, rows):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue()


def decision(rows):
    test = defaultdict(list)
    for r in rows:
        if r["phase"] == "test":
            test[r["date"], r["station"]].append(r)
    eligible = [pair for pair in test.values() if len(pair) == 2 and all(r["eligible"] == "1" for r in pair)]
    hits = sum(all(r["hit"] == "1" for r in pair) for pair in eligible)
    passed = hits >= 3 and hits >= 0.75 * len(eligible)
    errors = {}
    for field in ("local_error_s", "global_error_s", "delay_error_s"):
        by_site = [mean(abs(float(r[field])) for r in pair) for pair in eligible]
        errors[field] = mean(by_site) if by_site else None
    return len(test), len(eligible), hits, passed, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="directory containing the four NASA split files")
    args = parser.parse_args()
    data = table(("date", "station", "channel", "utc", "kelvin", "flags"), sorted(extract(args.cache)))
    results = table(FIELDS, minima(csv.DictReader(io.StringIO(data))))
    (HERE / "hfe.csv").write_text(data)
    (HERE / "minima.csv").write_text(results)
    print(decision(read(HERE / "minima.csv")))
