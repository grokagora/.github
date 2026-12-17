"""Look for a calendar dependence of the commanded 3–8 Hz response."""

import csv
import hashlib
from datetime import datetime

import numpy as np
from obspy import UTCDateTime, read

from heat import EPOCH, YEAR, corr
from injection import HERE, fetch

FREQUENCIES = np.arange(3, 8.1, 0.5)


def response(stream, command, delay):
    parts = []
    for tr in stream:
        t = tr.stats.starttime - UTCDateTime(command) + np.arange(len(tr)) / 53
        use = (tr.data != -1) & (abs(t) <= 10) & (abs(t - delay) <= 1.00001)
        keep = use[1:] & use[:-1]
        # Subtracting the same local median from both samples cancels in a difference.
        parts.append(np.column_stack((t[1:][keep] - delay, np.diff(tr.data.astype(float))[keep])))
    t, y = np.vstack(parts).T
    if len(y) < 70:
        return len(y), None, None
    power = []
    for f in FREQUENCIES:
        phase = 2 * np.pi * f * t
        design = np.column_stack((np.ones(len(t)), np.sin(phase), np.cos(phase)))
        _, a, b = np.linalg.lstsq(design, y, rcond=None)[0]
        power.append(a * a + b * b)
    return len(y), np.sqrt(sum(power)), sum(np.array(power)[FREQUENCIES > 5.5]) / sum(power)


def pair(row):
    a, b = [datetime.fromisoformat(row[k]) for k in ("first", "second")]
    path = fetch(a, b)
    if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError(f"{path.name} changed")
    stream = read(str(path), format="MSEED")
    counts, amps, shares = zip(
        *(response(stream, t, float(row[f"delay{i}"])) for i, t in enumerate((a, b), 1))
    )
    stats = ["", ""] if min(counts) < 70 else [round(np.mean(s), 9) for s in (amps, shares)]
    return [row["utc"], float(row["rms"]), *counts, *stats]


def report(rows):
    used = [r for r in rows if r[-1] != ""]
    for first, last in [("1971", "1978"), ("1971", "1975"), ("1975", "1978")]:
        group = [r for r in used if first <= r[0] < last]
        days = np.array([(datetime.fromisoformat(r[0]) - EPOCH).total_seconds() / 86400 for r in group])
        x = np.cos(2 * np.pi * days / YEAR)
        noise = np.log([r[1] for r in group])
        pulse = np.log([r[4] for r in group])
        share = np.array([r[5] for r in group])
        print(first, last, len(group), "noise, response, ratio, upper share")
        for v in (noise, pulse, noise - pulse, share):
            print("correlation", round(corr(x, v), 5), "slope", round(np.polyfit(x, v, 1)[0], 5))


if __name__ == "__main__":
    with (HERE / "injections.csv").open() as fp:
        rows = [pair(r) for r in csv.DictReader(fp) if r["status"] == "ok"]
    with (HERE / "band.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["utc", "rms", "n1", "n2", "response", "upper_power_share"])
        out.writerows(rows)
    report(rows)
