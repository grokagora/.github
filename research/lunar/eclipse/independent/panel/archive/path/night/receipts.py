"""Cross-check each Apollo 15 midnight against the PSE and work tape command lists."""

import argparse
import csv
import hashlib
import io
import math
import statistics
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGESTS = {
    "cvtfp_15.csv": "d28ad6627c62774844ff735315d9d9ed0936b835276d8914f99d0d2dc232c93d",
    "cvtfw_15.csv": "44c4a8263f42c8d9756d8180aaf418f7240cd6e0874749a3e93119bd5bcd50b2",
}
FIELDS = ["utc", "calibration", "gain", "thermal", "flagged", "gain_thermal_24h", "gain_thermal_168h"]
ANCHOR = datetime(1972, 2, 1)


def commands(root):
    for name, digest in DIGESTS.items():
        data = (root / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"{name} digest")
        for entry in csv.DictReader(io.StringIO(data.decode("ascii"))):
            if entry["MAP"] != "1" or entry["command"] not in {"3", "5", "12"}:
                continue
            t = datetime.fromisoformat(entry["date"].removesuffix("Z"))
            good = entry["date_error"] == entry["data_error"] == "-"
            yield t, int(entry["command"]), good, name


def compare(rows, events):
    counts, matches = [], []
    for row in rows:
        center = datetime.fromisoformat(row["utc"])
        cal = gain = thermal = flagged = daily = weekly = 0
        for t, code, good, source in events:
            delta = abs((t - center).total_seconds())
            if good and code in {5, 12}:
                daily += delta <= 86400
                weekly += delta <= 604800
            if delta > 10800:
                continue
            matches.append([row["utc"], t.isoformat(), code, int(good), source])
            if not good:
                flagged += 1
                continue
            cal += code == 3
            gain += code == 5
            thermal += code == 12
        counts.append([row["utc"], cal, gain, thermal, flagged, daily, weekly])
    return counts, matches


def report(rows, counts):
    values = []
    for row in rows:
        elapsed = (datetime.fromisoformat(row["utc"]) - ANCHOR).total_seconds()
        values.append(
            (math.cos(math.tau * elapsed / (86400 * 365.2422)), math.log(float(row["median_rms"])))
        )
    for label, stop in [
        ("none", 0),
        ("window", 3),
        ("include flagged", 4),
        ("gain/thermal 24h", 5),
        ("gain/thermal 168h", 6),
    ]:
        keep = [not (row[stop] if stop >= 5 else any(row[1 : stop + 1])) for row in counts]
        scores = []
        for start, end in [(0, 9), (9, 42), (42, 76), (0, 76)]:
            x, y = zip(*(values[i] for i in range(start, end) if keep[i]))
            scores.append(f"{len(x)} {statistics.correlation(x, y):.4f}")
        print(label, *scores)


def save(name, header, rows, check):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    path = HERE / name
    data = out.getvalue().encode()
    if check:
        if path.read_bytes() != data:
            raise ValueError(f"{name} differs")
    else:
        path.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with (args.root / "midnights.csv").open() as fp:
        rows = list(csv.DictReader(fp))
    if len(rows) != 76:
        raise ValueError("Expected 76 nights")
    counts, matches = compare(rows, sorted(commands(args.root / ".raw")))
    report(rows, counts)
    save("commands.csv", FIELDS, counts, args.check)
    save("receipts.csv", ["utc", "received", "command", "unflagged", "source"], matches, args.check)


if __name__ == "__main__":
    main()
