"""Read command receipts, radio quality and raw cell counts at Apollo 12, 14 and 15."""

import csv
from bisect import bisect_left
from collections import Counter
from datetime import datetime, timedelta
from statistics import median
from struct import Struct

from readings import HERE, RESTART
from readings import shield_raw as pse

OCEAN = {"site": "12", "file": "p12s/pse.a12.1.1", "md5": "68c8bd942ec4af45c7327a50420b6ce7"}
WORD46 = Struct(">H")
HADLEY = {"site": "15", "file": "p15s/pse.a15.1.1", "md5": "5628e67a3318e8372d387a675833572e"}
VISIT = {"site": "14", "file": "p14s/pse.a14.1.1", "md5": "bdadeae9b7efa1b5e7e3c04eb7b37f89"}


def frames(src, start, end):
    origin = datetime(start.year, 1, 1) - timedelta(days=1)
    with pse.fetch(src).open("rb") as fp:
        while block := fp.read(19456):
            kind, site, _, _, yr, fmt, _, flags = pse.HEADER.unpack_from(block)
            if (kind, site, yr, fmt) != (1, int(src["site"]), start.year, 0):
                raise ValueError("Unexpected frame header")
            for i, (hi, lo, sync, hk) in enumerate(pse.FORMATS[fmt].iter_unpack(memoryview(block)[16:])):
                t = origin + timedelta(milliseconds=((hi & 0x7fffffff)<<4) + (lo>>28))
                if start <= t < end:
                    reason = pse.invalid(flags, i, hi, lo, sync, 0)
                    # Apollo 14 carries verification in word 5, the other sites in 46.
                    cmd = lo & 1023 if site == 14 else WORD46.unpack_from(block, 16+72*i+56)[0] >> 6
                    accepted = cmd >> 1 if not reason and cmd < 256 and cmd & 1 else None
                    yield t, reason, accepted, (sync >> 1) & 127, hk >> 22, lo >> 24 & 15


def inspect(src, start, end, filename):
    counts = Counter()
    cells = {ch: [] for ch in pse.SOLAR.values()}
    commands = []
    with (HERE / filename).open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["utc", "station_id", "accepted_octal", "cell", "count", "rejection"])
        for t, reason, cmd, frame, value, receiver in frames(src, start, end):
            counts[reason or "valid"] += 1
            ch = pse.SOLAR.get(frame) if not reason and value <= 255 else None
            if ch:
                cells[ch].append((t, value))
            if cmd is not None:
                commands.append((t, cmd))
            if cmd is not None or ch or reason:
                out.writerow([t.isoformat(timespec="milliseconds"), receiver,
                              f"{cmd:03o}" if cmd is not None else "", ch or "",
                              value if ch else "", reason or ""])
    print(start.date(), counts, len(commands), "commands")
    return cells, commands


def shadow(traces, start):
    end = start + timedelta(seconds=156)
    affected = 0
    flank = timedelta(minutes=5)
    for series in traces.values():
        i, j, k, m = [bisect_left(series, (t,)) for t in (start-flank, start, end, end+flank)]
        before = [x for _, x in series[i:j]]
        during = [x for _, x in series[j:k]]
        after = [x for _, x in series[k:m]]
        if min(len(before), len(after)) < 3 or len(during) < 2:
            return None
        baseline = min(median(before), median(after))
        if baseline > 0 and min(during) <= .8 * baseline:
            affected += 1
    return affected >= 2


def visit():
    cells, cmds = inspect(VISIT, datetime(1971, 2, 6, 8), datetime(1971, 2, 6, 13), "traverse/station.csv")
    when = datetime(1971, 2, 6, 12, 0, 14)
    grid = [when.replace(hour=8, minute=11, second=0)+timedelta(minutes=i) for i in range(275)]
    print("visit shadow", shadow(cells, when), "grid", Counter(shadow(cells, t) for t in grid))
    print("commands within 5 minutes", [(str(t), f"{cmd:03o}") for t, cmd in cmds if abs((t-when).total_seconds()) <= 300])
    for ch, series in cells.items():
        print(ch, [(t.strftime("%H:%M:%S"), x) for t, x in series if -150 <= (t-when).total_seconds() <= 300])


def restart():
    cells, cmds = inspect(RESTART, datetime(1976, 2, 19, 4), datetime(1976, 2, 19, 5), "restart.csv")
    ref, = (t for t, cmd in cmds if cmd == 0o27)
    print("Power up", ref)
    for ch, series in cells.items():
        data = [((t-ref).total_seconds(), x) for t, x in series]
        print(ch, "last before", max(v for v in data if v[0] < 0),
              "first 2 minutes", [v for v in data if 0 <= v[0] < 120],
              "next 10 median", median(x for u, x in data if 120 <= u < 720))


def hadley():
    first = datetime(1971, 8, 1, 12, 45)
    minute = timedelta(minutes=1)
    width = timedelta(seconds=156)
    end = first + 321*minute
    cells, cmds = inspect(HADLEY, first-5*minute, end+width+5*minute, "traverse/hadley.csv")
    print("Power commands", [(t, cmd) for t, cmd in cmds if cmd in (0o27, 0o31)])
    for t in (first.replace(hour=17, minute=9, second=45), first.replace(hour=17, minute=27, second=30)):
        print(t, shadow(cells, t))
        for ch, series in cells.items():
            print(ch, [x for s, x in series if t-5*minute <= s < t],
                  [x for s, x in series if t <= s < t+width],
                  [x for s, x in series if t+width <= s < t+width+5*minute])
    grid = {first+i*minute: shadow(cells, first+i*minute) for i in range(322)}
    print("Minute grid", Counter(grid.values()), [str(t.time()) for t in grid if grid[t]])


def ocean():
    first = datetime(1969, 11, 20, 3, 55)
    minute = timedelta(minutes=1)
    cells, cmds = inspect(OCEAN, first-5*minute, first+237*minute, "traverse/ocean.csv")
    print("Power commands", [(t, cmd) for t, cmd in cmds if cmd in (0o27, 0o31)])
    target = datetime(1969, 11, 20, 4, 22, 34)
    print("SIDE", shadow(cells, target))
    grid = {first+i*minute: shadow(cells, first+i*minute) for i in range(230)}
    print("Minute grid", Counter(grid.values()), [str(t.time()) for t in grid if grid[t]])


if __name__ == "__main__":
    restart()
    visit()
    hadley()
    ocean()
