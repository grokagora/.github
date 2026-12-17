"""Re-read the visit as big-endian halfwords and audit frame continuity."""

import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import pairwise
from pathlib import Path
from statistics import median
from struct import Struct

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[2] / ".raw"
DIGEST = {15: "41b00f55bd2c45a27828a568573582d2c292794c0ea9c76230339f73ec78d295",
          14: "6477bf5d5af2d25d7016c535c8bc92df8de5ee14b901fc3f9627980924d3f7cb"}
SOLAR = {84: "AX4", 26: "AX5", 41: "AX6"}
CHANNELS = {83: "AX1", 30: "AX2", 56: "AX3", 9: "AB1", 35: "AE8", 68: "AL4",
            27: "AT1", 42: "AT2"} | SOLAR
NOON = datetime(1971, 2, 6, 12)
MINUTE = timedelta(minutes=1)
WIDTH = timedelta(seconds=156)


def decode(site):
    data = (RAW / f"pse.a{site}.1.1").read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST[site]:
        raise ValueError("Unexpected visit tape")
    for record, block in enumerate(Struct(">9728H").iter_unpack(data)):
        if block[:2] != (1, site) or block[4:6] != (1971, 0):
            raise ValueError(f"Bad header at record {record}")
        for i in range(270):
            pos = 8 + i * 36
            a, b, c, command, sync, count = block[pos:pos+6]
            frame = (count >> 1) & 127
            if (block[7] >> (i // 90) & 1 or a >= 32768 or c & 254 != 2 or
                    sync != 0xe241 or count >> 8 != 0xd9 or frame >= 90):
                continue
            dt = timedelta(milliseconds=a * 2**20 + b * 16 + c // 4096)
            value = block[pos+20] >> 6
            command = command & 1023 if site == 14 else block[pos+28] >> 6
            code = f"{command >> 1:03o}" if command < 256 and command & 1 else ""
            yield datetime(1970, 12, 31) + dt, record, i, c >> 8 & 15, frame, value, code, count & 1


def match(series, t):
    hits = 0
    for samples in series.values():
        u = t + WIDTH
        before = [x for s, x in samples if t-5*MINUTE <= s < t]
        inside = [x for s, x in samples if t <= s < u]
        after = [x for s, x in samples if u <= s < u+5*MINUTE]
        if len(inside) < 2 or min(len(before), len(after)) < 3:
            return None
        baseline = min(median(before), median(after))
        hits += baseline > 0 and min(inside) <= .8 * baseline
    return hits >= 2


def run(site, center, table, detail, start, end):
    rows = list(decode(site))
    visit = [r for r in rows if center-3*MINUTE <= r[0] < center+6*MINUTE]
    if len(visit) != 894:
        raise ValueError(f"Incomplete recording at {site}")
    gaps = Counter()
    for a, b in pairwise(visit):
        dt = round((b[0]-a[0]).total_seconds()*1000)
        if not (600 <= dt <= 608 and b[4] == (a[4]+1) % 90 and b[3] == a[3] and b[5] < 256):
            raise ValueError(f"Frame discontinuity at {b}")
        gaps[dt] += 1
    bits = "10110" if site == 14 else "10011"
    for t, _, _, _, f, _, _, mode in visit:
        if 1 <= f <= 5 and mode != int(bits[f-1]):
            raise ValueError(f"Wrong station at {t}")
    print(len(visit), "frames, receiver", visit[0][3], "intervals (ms)", gaps)
    with (HERE / detail).open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["utc", "record", "slot", "receiver", "frame", "channel", "count", "accepted_octal", "mode"])
        for t, record, i, rx, f, x, cmd, mode in visit:
            out.writerow([t.isoformat(timespec="milliseconds"), record, i, rx, f, CHANNELS.get(f, ""), x, cmd, mode])

    series = defaultdict(list)
    actual = []
    for t, _, _, rx, frame, x, code, mode in rows:
        ch = SOLAR.get(frame, "") if x <= 255 else ""
        if ch:
            series[ch].append((t, x))
        if (ch or code) and start <= t < end:
            actual.append([t.isoformat(timespec="milliseconds"), str(rx), code, ch, str(x) if ch else "", ""])
    with (HERE / table).open() as fp:
        if actual != [r for r in list(csv.reader(fp))[1:] if not r[-1]]:
            raise ValueError(f"The halfword decoder disagrees with {table}")
    print("Solar and command rows agree", len(actual))
    if site == 15:
        for ch, samples in sorted(series.items()):
            v = [x for t, x in samples if start+5*MINUTE <= t < end-5*MINUTE-WIDTH]
            print(ch, len(v), "Hadley samples, five lowest", sorted(v)[:5])
        grid = {n: match(series, start+(5+n)*MINUTE) for n in range(322)}
        if [n for n in grid if grid[n]] != [264, 265] or None in grid.values():
            raise ValueError("Unexpected Hadley matches")
        if not match(series, datetime(1971, 8, 1, 17, 9, 45)) or match(series, datetime(1971, 8, 1, 17, 27, 30)) is not False:
            raise ValueError("Hadley tests changed")
        return
    for ch, samples in sorted(series.items()):
        eva = [x for t, x in samples if "08:11:15" <= str(t.time()) < "12:45:56" and t.date() == NOON.date()]
        print(ch, len(eva), "EVA samples, ten lowest", sorted(eva)[:10],
              "full tape count below 2", sum(x < 2 for _, x in samples))
    grid = {n: match(series, NOON+n*MINUTE) for n in range(-229, 46)}
    print("Minute grid", Counter(grid.values()), "matches", [n for n in grid if grid[n]])
    print("Overlapping visit excluded", Counter(v for n, v in grid.items()
          if n*60+156 <= 14 or n*60 >= 170))
    if not match(series, NOON + timedelta(seconds=14)):
        raise ValueError("Visit prediction failed")


if __name__ == "__main__":
    run(14, NOON, "station.csv", "detail.csv", NOON-240*MINUTE, NOON+60*MINUTE)
    run(15, datetime(1971, 8, 1, 17, 10), "hadley.csv", "hadley-detail.csv",
        datetime(1971, 8, 1, 12, 40), datetime(1971, 8, 1, 18, 11) + WIDTH)
