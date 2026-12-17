"""Count published Apollo window starts, ignoring all assigned types."""

import csv
import gzip
import io
from bisect import bisect_left
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOONS = HERE.parent / "moons.csv"
CATALOG = HERE.parents[1] / "replication" / "five" / "calendar"
CONTACTS = ("p1", "u1", "u2", "maximum", "u3", "u4", "p4")
FIELDS = ("eclipse_date", "station", "offset", "full_moon_ut", *CONTACTS,
          "starts_p", "starts_u", "starts_total", "start_rows")
SHIFTS = (-2, -1, 0, 1, 2)


def table(header, rows):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return output.getvalue()


def read_windows(station):
    with gzip.open(CATALOG / f"sp{station}.csv.gz", "rt") as source:
        entries = [(datetime.strptime(r["Start"], "%d/%m/%Y %H:%M"), r["ID"])
                   for r in csv.DictReader(source) if r["Start"] != "NaT"]
    return sorted(entries)


def pairs(windows):
    with MOONS.open() as f:
        moons = list(csv.DictReader(f))
    full = [datetime.fromisoformat(r["full_moon_ut"]) for r in moons]
    for i, moon in enumerate(moons):
        if moon["kind"] != "T":
            continue
        times = [datetime.fromisoformat(moon[key]) for key in CONTACTS]
        for station, starts in windows.items():
            first, last = starts[0][0], starts[-1][0]
            if not first < full[i] < last:
                continue
            for offset in (0, -1, 1, -2, 2):
                j = i + offset
                if j < 0 or j >= len(moons) or not first < full[j] < last:
                    continue
                if offset and moons[j]["kind"]:
                    continue
                delta = full[j] - full[i]
                yield full[i].date(), station, offset, full[j], [t + delta for t in times]


def samples(windows):
    for date, station, offset, full, times in pairs(windows):
        starts = windows[station]
        edges = [bisect_left(starts, (t,)) for t in times]
        counts = [edges[-i-1] - edges[i] for i in range(3)]
        rows = " ".join(row for _, row in starts[edges[0]:edges[-1]])
        yield (date, station, offset, full.isoformat(), *(t.isoformat() for t in times),
               *counts, rows)


def shifts(windows):
    for date, station, offset, _, times in pairs(windows):
        if offset:
            continue
        starts = windows[station]
        counts = []
        for days in SHIFTS:
            a = bisect_left(starts, (times[0] + timedelta(days=days),))
            b = bisect_left(starts, (times[-1] + timedelta(days=days),))
            counts.append(b-a)
        yield date, station, *counts


def files():
    windows = {s: read_windows(s) for s in (14, 15, 16)}
    yield "matches.csv", table(FIELDS, samples(windows))
    yield "shifts.csv", table(("eclipse_date", "station", *SHIFTS), shifts(windows))


if __name__ == "__main__":
    for name, content in files():
        (HERE / name).write_text(content)
