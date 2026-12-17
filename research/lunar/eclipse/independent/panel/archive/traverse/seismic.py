# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "obspy==1.5.2"]
# ///
"""Audit Apollo 14 gain changes, seismic contrasts and station-stop tests."""

import argparse
import csv
import hashlib
import subprocess
import sys
from bisect import bisect_left, insort
from datetime import datetime
from pathlib import Path

import numpy as np
import obspy
from scipy import signal
from scipy.ndimage import maximum_filter1d

HERE = Path(__file__).resolve().parent
ZERO = datetime(1971, 2, 6)
CHANNEL = {23: "AL1", 38: "AL2", 68: "AL4", 54: "AL7"}
# ALSEP-MT-03, Table 2, B-14. The count bounds are octal.
STATES = [(0, 0o25), (0o37, 0o110), (0o122, 0o172), (0o205, 0o314)]
DATES = {
    "S14": (
        "1971-02-06",
        "7419eb7cf461a839ee9a60b78fa866645b28383b2b7edd3b7238a255914f6cfe",
        84900,
        105900,
        [
            ("A", 85700, 92900),
            ("B", 93700, 94200),
            ("Delta", 94500, 94800),
            ("B1", 95100, 95500),
            ("B2", 100000, 100300),
            ("B3", 101700, 101900),
            ("C-prime", 102500, 104100),
            ("C1", 104300, 104900),
            ("C2", 105500, 105700),
        ],
    ),
    "S15": (
        "1971-08-01",
        "331ab7f9686882bba6cbb0e629b01104ee1a983ff8a6ef081a5b1081e110e4bb",
        124443,
        180638,
        [
            ("6", 132746, 143249),
            ("6a", 143511, 145640),
            ("7", 150025, 155009),
            ("4", 160259, 161944),
            ("8", 165515, 180508),
        ],
    ),
    "S16": (
        "1972-04-22",
        "c8f7b4ce39d33eb61cca5aeb1de22065b342fab753ad5b0b7fe823604051c6f9",
        172540,
        231724,
        [
            ("5", 185916, 195240),
            ("6", 200037, 202318),
            ("8", 203419, 214215),
            ("9", 214712, 222345),
            ("10", 224816, 231517),
        ],
    ),
}


def sec(hhmmss):
    return hhmmss // 10000 * 3600 + hhmmss // 100 % 100 * 60 + hhmmss % 100


def stamp(i):
    return f"{i // 3600:02}:{i // 60 % 60:02}:{i % 60:02}"


def write(name, columns, rows):
    with (HERE / name).open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(columns.split())
        out.writerows(rows)


def gains(archive):
    sys.path.insert(0, str(archive))
    from commands import VISIT, frames

    status = []
    steps = []
    sp = None
    for t, reason, cmd, frame, count, _ in frames(VISIT, ZERO.replace(hour=8), ZERO.replace(hour=13)):
        if reason:
            continue
        if cmd == 0o67:
            # SOP 2-8. Two morning pulses occur between consecutive AL4 samples.
            new = (sp + 1) % 4
            steps.append((t, 10 * (sp - new)))
            sp = new
        if frame not in CHANNEL:
            continue
        (state,) = (i for i, (a, b) in enumerate(STATES) if a <= count <= b)
        if frame == 68:
            if sp is not None and state != sp:
                raise ValueError(f"AL4 disagrees with command sequence at {t}")
            sp = state
        label = ["both_on", "LP_on", "SP_on", "both_off"][state] if frame == 54 else -10 * state
        status.append((t.isoformat(timespec="milliseconds"), CHANNEL[frame], count, f"{count:03o}", label))
    write("instrument.csv", "utc channel count octal db_or_calibration", status)
    return steps


def source(cache, site):
    date, digest, *_ = DATES[site]
    channels = "SHZ,ATT,MHZ,MH1,MH2" if site == "S14" else "SHZ,ATT"
    url = (
        "https://service.iris.edu/fdsnws/dataselect/1/query?net=XA"
        f"&sta={site}&cha={channels}&starttime={date}T00:00:00"
        f"&endtime={date}T23:59:59.999&format=miniseed"
    )
    midnight = obspy.UTCDateTime(date).timestamp
    path = cache / ("whole.mseed" if site == "S14" else site + ".mseed")
    cache.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        subprocess.run(["curl", "-fsSL", "--retry", "2", "-o", str(path), url], check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Different source bytes")
    st = obspy.read(str(path))
    tr = st.select(channel="SHZ")[0]
    att = st.select(channel="ATT")[0]
    raw = tr.data.astype(float)
    ref = att.data - midnight
    ok = att.data > 0
    delta = (tr.stats.starttime - att.stats.starttime) * 53
    tags = np.flatnonzero(ok) * 32 - delta
    if np.any(np.diff(ref[ok]) <= 0):
        raise ValueError("Non-monotone receiving times")
    # ATT carries receiving times. Interpolate the 32 short samples per frame.
    t = np.interp(np.arange(len(raw)), tags, ref[ok])
    bad = raw < 0
    missing = np.convolve(bad.astype(np.int8), np.ones(6, dtype=np.int8), "same") >= 6
    lost = np.diff(tags) > 40
    for start, end in zip(tags[:-1][lost], tags[1:][lost]):
        missing[max(0, int(start)) : int(end) + 1] = True
    raw[bad] = np.interp(np.flatnonzero(bad), np.flatnonzero(~bad), raw[~bad])
    idx = np.searchsorted(t, np.arange(86401))

    def sums(x):
        return np.diff(np.r_[0, np.cumsum(x)][idx])

    # Some traces have fixed missing slots in each group of 32.
    absent = bad[: len(bad) // 32 * 32].reshape(-1, 32).mean(axis=0) > 0.995
    expected = sums(~np.resize(absent, len(bad)))
    clean = sums(maximum_filter1d(missing, 107)) == 0
    observed = sums(~bad)
    clips = sums(((raw == 0) | (raw == 1023)) & ~bad)
    return raw, idx, clean & (observed >= 48), clean & (observed >= 0.9 * expected), clips


def amplitude(x, idx, valid, band):
    sos = signal.butter(4, band, btype="bandpass", fs=53, output="sos")
    z = signal.sosfiltfilt(sos, x)
    power = np.diff(np.r_[0, np.cumsum(z * z)][idx])
    return np.where(valid, np.log(np.maximum(1e-12, power) / np.maximum(1, np.diff(idx))) / 2, np.nan)


def roll(v, n):
    samples = sorted(v[:n][np.isfinite(v[:n])])
    medians = np.full(len(v), np.nan)
    for i, old in enumerate(v):
        count = len(samples)
        if count >= 0.8 * n:
            medians[i] = (samples[count // 2] + samples[(count - 1) // 2]) / 2
        if np.isfinite(old):
            samples.pop(bisect_left(samples, old))
        new = v[(i + n) % len(v)]
        if np.isfinite(new):
            insort(samples, new)
    return medians


def phase(y, site, method, segments, results):
    date, _, start, stop, stations = DATES[site]
    if site == "S16" and method.endswith("revised"):
        stations = [("4", 180126, 185916), ("5", 190405, 195240), *stations[1:]]
    v = y[sec(start) : sec(stop)]
    travel = roll(v, 60)
    margins = []
    for name, p, q in stations:
        a, b = sec(p) - sec(start), sec(q) - sec(start)
        pre = np.roll(travel, 90 - a)
        middle = np.roll(roll(v, b - a - 60), -a - 30)
        post = np.roll(travel, -b - 30)
        margin = np.minimum(pre, post) - middle
        margins.append(margin)
        levels = [round(x, 5) if np.isfinite(x) else "" for x in np.exp([pre[0], middle[0], post[0]])]
        segments.append([date, method, name, stamp(sec(p)), stamp(sec(q)), *levels, int(margin[0] > 0)])
    margins = np.array(margins)
    wins = (margins > 0).sum(axis=0)
    avg = margins.mean(axis=0)
    results.append(
        [
            site,
            method,
            np.isfinite(v).sum(),
            np.isfinite(margins[:, 0]).sum(),
            wins[0],
            (wins >= wins[0]).sum(),
            len(v),
            round(avg[0], 6) if np.isfinite(avg[0]) else "",
            (avg >= avg[0]).sum() if np.isfinite(avg[0]) else "",
        ]
    )
    return wins


def normalize(y, steps):
    z = y.copy()
    for t, db in steps:
        i = int((t - ZERO).total_seconds())
        z[i] = np.nan
        z[i + 1 :] -= db * np.log(10) / 20
    return z


def contrasts(y, z, rails, steps):
    for t, db in steps + [(ZERO.replace(hour=12, minute=2, second=50), 0)]:
        i = int((t - ZERO).total_seconds())
        for n in [10] if i < 43200 else [10, 30]:
            # Command seconds straddle two gains. Departure has no such exclusion.
            j = i + int(db != 0)
            pre, post = slice(i - n, i), slice(j, j + n)
            for x, label in [(y, "counts"), (z, "normalized"), (np.where(rails, np.nan, z), "no_rails")]:
                a, b = x[pre], x[post]
                before, after = np.exp([np.nanmean(a), np.nanmean(b)])
                yield [
                    t.isoformat(timespec="milliseconds"),
                    db,
                    n,
                    label,
                    rails[pre].sum(),
                    rails[post].sum(),
                    np.isfinite(a).sum(),
                    np.isfinite(b).sum(),
                    round(before, 5),
                    round(after, 5),
                    round(after / before, 6),
                    round(20 * np.log10(after / before), 4),
                ]


def ranks(y, method, start, end):
    bins = np.lib.stride_tricks.sliding_window_view(y[start:end], 30)
    good = np.isfinite(bins).sum(axis=1) >= 24
    m = np.full(len(bins), np.nan)
    m[good] = np.nanmean(bins[good], axis=1)
    diff = m[30:] - m[:-30]
    times = np.arange(len(diff)) + start + 30
    for pos, sign in ((43214, -1), (43370, 1)):
        j = np.nanargmax(np.where(abs(times - pos) <= 10, sign * diff, np.nan))
        yield [
            method,
            stamp(start),
            stamp(end),
            "fall" if sign < 0 else "rise",
            stamp(times[j]),
            "",
            round(np.exp(diff[j]), 5),
            int((sign * diff > sign * diff[j]).sum()) + 1,
            np.isfinite(diff).sum(),
            stamp(times[np.nanargmax(sign * diff)]),
            "",
        ]
    pairs = np.lib.stride_tricks.sliding_window_view(diff[120:], 61) - diff[:-180, None]
    near = (abs(times[:-180, None] - 43214) <= 10) & (
        abs(times[:-180, None] + np.arange(120, 181) - 43370) <= 10
    )
    j, k = np.unravel_index(np.nanargmax(np.where(near, pairs, np.nan)), pairs.shape)
    a, b = np.unravel_index(np.nanargmax(pairs), pairs.shape)
    yield [
        method,
        stamp(start),
        stamp(end),
        "rise_over_fall",
        stamp(times[j]),
        stamp(times[j] + k + 120),
        round(np.exp(pairs[j, k]), 5),
        int((pairs > pairs[j, k]).sum()) + 1,
        np.isfinite(pairs).sum(),
        stamp(times[a]),
        stamp(times[a] + b + 120),
    ]


def main(cache, archive, rovers):
    steps = gains(archive)
    segments, results, scans = [], [], []
    raw, idx, valid, _, rails = source(cache, "S14")
    for band in ((8, 23), (1.5, 23), (14, 23)):
        y = amplitude(raw, idx, valid, band)
        z = normalize(y, steps)
        for series, method in ((y, "counts"), (z, "normalized")):
            label = f"{band[0]}-{band[1]}_{method}"
            phase(series, "S14", label, segments, results)
            scans.extend(ranks(series, label, sec(81115), sec(124556)))
        if band != (8, 23):
            continue
        scans.extend(ranks(y, "8-23_counts", 0, 86400))
        scans.extend(ranks(np.where(rails, np.nan, z), "8-23_no_rails", sec(81115), sec(124556)))
        write(
            "contrasts.csv",
            "utc db_step seconds method rails_before rails_after n_before n_after "
            "before after ratio db_observed",
            contrasts(y, z, rails, steps),
        )
        write(
            "seismic.csv",
            "utc rms_counts normalized rail_samples",
            (
                [stamp(i), *[round(np.exp(x[i]), 5) if np.isfinite(x[i]) else "" for x in (y, z)], rails[i]]
                for i in range(sec(81115), sec(124556))
            ),
        )
    if rovers:
        for index, method in [(2, "8-23_counts"), (3, "8-23_slots"), (3, "8-23_slots_revised")]:
            wins = []
            for site in ("S15", "S16"):
                data = source(cache, site)
                y = amplitude(*data[:2], data[index], (8, 23))
                wins.append(phase(y, site, method, segments, results))
            counts = np.convolve(*[np.bincount(w) for w in wins])
            observed = sum(w[0] for w in wins)
            results.append(
                ["S15+16", method, "", "", observed, counts[observed:].sum(), counts.sum(), "", ""]
            )
    write("stops.csv", "date method stop arrival_utc departure_utc pre center post hit", segments)
    write(
        "phase.csv",
        "site method valid_seconds usable_stops hits at_least shifts mean_margin margin_at_least",
        results,
    )
    write(
        "ranks.csv", "method start end event first second ratio rank eligible best_first best_second", scans
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--archive", type=Path, default=HERE.parent)
    parser.add_argument("--rovers", action="store_true")
    args = parser.parse_args()
    main(args.cache, args.archive, args.rovers)
