# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Check catalogs and measure individual component matches under stricter masks."""

import argparse
from datetime import datetime, timedelta

import numpy as np
from obspy import UTCDateTime
from scipy.ndimage import maximum_filter1d

from stacks import HORIZONTAL, VERTICAL, stacks
from telemetry import survivors
from train import N, RATE, WIDTH, normalized, records, save, trace, window
import catalog
from prior.run import equipment_tables, sources


def equipment(targets):
    sources(False)
    dates = {datetime.strptime(t["id"], "%Y-%j").date().isoformat() for t in targets}
    intervals = []
    for group in equipment_tables():
        command = next(group)[0] == "date"
        for row in group:
            day = row[0][:10] if command else row[2][:10]
            if day not in dates:
                continue
            if command:
                t = datetime.fromisoformat(row[0].removesuffix("Z"))
                intervals.append(("command", row[-1], t, t))
            else:
                intervals.append(("glitch", row[6], datetime.fromisoformat(row[2]), datetime.fromisoformat(row[3])))
    return intervals


def catalogs(targets, hardware):
    for name, entries in catalog.catalogs():
        for r in targets:
            day = datetime.strptime(r["id"], "%Y-%j")
            anchor = day + timedelta(seconds=float(r["aligned_s"]))
            begin, end = anchor+timedelta(seconds=120), anchor+timedelta(seconds=1140)
            hits = [entry for entry in entries if entry[0] <= end and entry[1] >= begin]
            nearest = min(entries, key=lambda x: abs(x[0]-anchor))
            for a, b, event, kind in hits or [nearest]:
                yield (r["id"], r["aligned_s"], name, event, kind, a.isoformat(), b.isoformat(),
                       f"{(a-anchor).total_seconds():.3f}", int(bool(hits)))
    for r in targets:
        day = datetime.strptime(r["id"], "%Y-%j")
        anchor = day + timedelta(seconds=float(r["aligned_s"]))
        for station in ("12", "14", "15", "16"):
            commands = [a for kind, s, a, _ in hardware if kind == "command" and s == station and a.date()==day.date()]
            if commands:
                nearest = min(commands, key=lambda x: abs(x-anchor))
                yield (r["id"], r["aligned_s"], "command"+station, "", "", nearest.isoformat(), nearest.isoformat(),
                       f"{(nearest-anchor).total_seconds():.3f}", int(anchor <= nearest <= anchor+timedelta(seconds=1140)))


def keep_times(day, station, hardware):
    beginning = datetime.strptime(day, "%Y-%j")
    keep = np.ones(N, bool)
    for kind, site, a, b in hardware:
        if kind != "glitch" or station != site or beginning.date() != a.date():
            continue
        lo = max(0, int(((a-beginning).total_seconds()-20)*RATE))
        hi = int(((b-beginning).total_seconds()+20)*RATE)+1
        keep[lo:hi] = False
    return keep


def off_rails(day, station, channel):
    stamp = UTCDateTime(datetime.strptime(day, "%Y-%j"))
    att = trace(day, station, "att")
    tr = trace(day, station, channel)
    good = att.data != -1
    control = att.times(reftime=stamp)[good]
    correction = att.data[good]-stamp.timestamp-control
    selected = (tr.data == 0) | (tr.data == 1023)
    nominal = tr.times(reftime=stamp)[selected]
    corrected = nominal + np.interp(nominal, control, correction)
    index = np.rint(corrected*RATE).astype(int)
    rail = np.zeros(N, bool)
    rail[index[(index >= 0) & (index < N)]] = True
    return ~maximum_filter1d(rail, size=40*RATE+1), rail


def corr(x, y, keep):
    if keep.sum() < 60*RATE:
        return ""
    return f"{normalized(x[keep]) @ normalized(y[keep]):.8f}"


def components(targets, hardware):
    for stations, channels, intervals in [(("12", "14", "15", "16"), HORIZONTAL, (120, 660)),
                                          (("12", "15", "16"), VERTICAL, (120,))]:
        templates, _ = stacks(stations, channels, intervals)
        for r in targets:
            day = r["id"]
            index = round(float(r["aligned_s"])*RATE)
            for station, record in zip(stations, records(day, stations), strict=True):
                keep = keep_times(day, station, hardware)
                for j, channel in enumerate(channels):
                    clean, rails = off_rails(day, station, channel)
                    for start in intervals:
                        begin = index+start*RATE
                        ix = slice(begin, begin+WIDTH)
                        q = int(r["sign"])*window([record], index, start)[j]
                        ref = templates[r["family"], station, start][j]
                        k = keep[ix]
                        strict = k & clean[ix]
                        yield (day, r["aligned_s"], station, channel, start, f"{q.shape[0]/RATE:.3f}",
                               f"{normalized(q) @ ref:.8f}", rails[ix].sum(), f"{k.sum()/RATE:.3f}",
                               corr(q, ref, k), f"{strict.sum()/RATE:.3f}", corr(q, ref, strict))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    targets = survivors()
    hardware = equipment(targets)
    header = ("day", "anchor_s", "table", "event", "type", "start", "end", "offset_s", "overlap")
    save("five/overlaps.csv", header, catalogs(targets, hardware), args.check)
    header = ("day", "anchor_s", "station", "channel", "start_s", "duration_s", "all", "rails",
              "kept_s", "without_glitches", "strict_s", "without_glitches_or_rails")
    save("five/components.csv", header, components(targets, hardware), args.check)
