# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""When and where do the type-1 frequency peaks appear in the work tapes?"""

import argparse
from datetime import datetime

import numpy as np
from scipy import signal

from sp import PACKAGES, ROOT, events, grid, raw, rows, save
from reserved import selected
from search import stamp

BANDS = ((3.7, 4.3), (7.7, 8.3))
HEADER = ("date", "window", "station", "type", "count", "peak_mid_s", "db4", "db8", "joint_db",
          "matched_seconds", "match_max_db", "seconds_10db", "rails", "gap_seconds")


def windows(event):
    day = datetime.strptime(event.date, "%Y-%j")
    if event.kind == "outside":
        for row in rows(ROOT.parent / ".raw" / "sp16.csv"):
            if row["ID"] == "7335":
                a, b = [(datetime.strptime(row[k], "%d/%m/%Y %H:%M")-day).total_seconds() for k in ("Start", "End")]
                yield row["ID"], 16, row["Type"], a, b
                return
        raise ValueError("Missing S16 window")
    for row in rows(ROOT / "overlaps.csv"):
        if row["day"] != event.date or row["type"] != "1" or row["overlap"] != "1":
            continue
        a, b = [(datetime.fromisoformat(row[k])-day).total_seconds() for k in ("start", "end")]
        yield row["event"], int(row["table"][1:3]), row["type"], a, b


def power(event, station):
    times, counts = raw(event, station)
    hz, data, bad = grid(times, counts)
    start = int(np.ceil((hz[0]-event.anchor)/10)*10)
    first = round((event.anchor+start-hz[0])*53)
    frames = (len(data)-first)//530
    part = slice(first, first+frames*530)
    f, p = signal.periodogram(data[part].reshape(-1, 530), fs=53, window="hann")
    bins = np.array([p[:, (f>=lo) & (f<=hi)].sum(1) for lo, hi in BANDS]).T
    center = event.anchor + start + np.arange(frames)*10 + 5
    ok = ~bad[part].reshape(-1, 530).any(1)
    db = 10*np.log10(np.maximum(bins, 1e-20)/np.median(bins[ok], axis=0))
    db[~ok] = np.nan
    counts_window = (times >= event.anchor+120) & (times < event.anchor+600)
    rails = np.sum(counts_window & ((counts == 0) | (counts == 1023)))
    gaps = bad[(hz >= event.anchor+120) & (hz < event.anchor+600)].sum()/53
    return center, db, rails, gaps


def report(event):
    signals = {station: power(event, station) for station in PACKAGES}
    day = stamp(event.date, event.anchor).strftime("%Y-%j")
    for key, site, kind, lo, hi in windows(event):
        t, d, _, _ = signals[site]
        ix = np.where((t >= lo) & (t < hi) & np.isfinite(d[:, 0]))[0]
        scores = d[ix].mean(1) if kind == "1" else d[ix, 1]
        peak = t[ix[np.argmax(scores)]]
        for station, (t, db, rails, gaps) in signals.items():
            idx = np.flatnonzero(t == peak).item()
            joint = db.mean(1)
            use = (t >= event.anchor + 120) & (t < event.anchor + 600) & np.isfinite(joint)
            high = (t >= lo) & (t < hi) & (joint > 10)
            yield (day, key, station, kind, len(ix), peak-event.anchor,
                   *(f"{value:.3f}" for value in (*db[idx], joint[idx])),
                   use.sum()*10, f"{np.max(joint[use]):.3f}", high.sum()*10, rails, f"{gaps:.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    targets = [e for e in events() if e.kind == "candidate"]
    targets.extend(e for _, e in selected() if e.kind == "outside")
    save("five/short/thermal.csv", HEADER, (r for e in targets for r in report(e)), args.check)
