# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "obspy==1.5.2"]
# ///
"""Rank the fixed SHZ splits on the three fixed-gain LP axes through EVA 2."""

import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np
import obspy

HERE = Path(__file__).resolve().parent
DIGEST = "7419eb7cf461a839ee9a60b78fa866645b28383b2b7edd3b7238a255914f6cfe"
AXES = ("MH1", "MH2", "MHZ")
EVA = np.arange(8 * 3600 + 11 * 60 + 15, 12 * 3600 + 45 * 60 + 56 + 1)
EVENTS = [(43214, -1, 1), (43370, 1, 0)]


def stamp(i):
    return f"{i // 3600:02}:{i // 60 % 60:02}:{i % 60:02}"


def samples(st, channel):
    tr = st.select(channel=channel)[0]
    att = st.select(channel="ATT")[0]
    ref = att.data - obspy.UTCDateTime("1971-02-06").timestamp
    tags = (
        np.flatnonzero(att.data > 0) * 4
        - (tr.stats.starttime - att.stats.starttime) * tr.stats.sampling_rate
    )
    times = np.interp(np.arange(len(tr.data)), tags, ref[att.data > 0])
    x = tr.data.astype(float)
    valid = (x > 0) & (x < 1023)
    ok = valid[:-1] & valid[1:] & (np.diff(times) < 0.2) & (np.diff(times) > 0.1)
    return np.searchsorted(times, EVA), np.abs(np.diff(x)), ok, (x == 0) | (x == 1023)


def check(channel, trace):
    idx, delta, ok, rail = trace
    for split in (34123, 34143, 43214, 43322, 43370):
        start = split + int(split <= 43214)
        for n in [10] if split < 43200 else [10, 30]:
            out = []
            for begin in (split - n, start):
                i = begin - EVA[0]
                a, b = idx[i], idx[i + n]
                pairs = delta[a : b - 1][ok[a : b - 1]]
                out.append([b - a, rail[a:b].sum(), len(pairs), np.median(pairs), round(pairs.mean(), 4)])
            yield [channel, stamp(split), n, *out[0], *out[1], round(out[1][3] / out[0][3], 4)]


def windows(trace, n):
    idx, delta, ok, _ = trace
    m = np.full(len(idx) - n, np.nan)
    count = np.zeros(len(m), int)
    for i, (a, b) in enumerate(zip(idx[:-n], idx[n:])):
        if b <= a + 1:
            continue
        d = delta[a : b - 1][ok[a : b - 1]]
        count[i] = len(d)
        if len(d):
            m[i] = np.median(d)
    return m, count


def rank(medians, counts, n, axes, threshold):
    keep = (counts >= n * threshold) & (medians > 0)
    avg = np.mean(np.log(np.where(keep, medians, np.nan)), axis=0)
    for event, sign, skip in EVENTS:
        diff = sign * (avg[n + skip :] - avg[: -n - skip])
        times = EVA[n : -n - skip]
        i = event - times[0]
        j = np.nanargmax(diff)
        ratio = np.exp(sign * diff[i])
        yield [
            "+".join(axes),
            threshold,
            n,
            stamp(event),
            skip,
            round(ratio, 5) if np.isfinite(ratio) else "",
            (diff > diff[i]).sum() + 1 if np.isfinite(ratio) else "",
            np.isfinite(diff).sum(),
            stamp(times[j]),
            round(np.exp(sign * diff[j]), 5),
        ]


def run(cache):
    path = cache / "whole.mseed"
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Run seismic.py to restore the expected S14 input")
    st = obspy.read(str(path))
    traces = [samples(st, channel) for channel in AXES]
    with (HERE / "lp_control.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(
            [
                "channel",
                "utc",
                "seconds",
                "samples0",
                "rails0",
                "pairs0",
                "median0",
                "mean0",
                "samples1",
                "rails1",
                "pairs1",
                "median1",
                "mean1",
                "median_ratio",
            ]
        )
        for channel, trace in zip(AXES, traces):
            out.writerows(check(channel, trace))
    with (HERE / "lp_rank.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(
            [
                "axes",
                "pairs_per_sec",
                "seconds",
                "utc",
                "gap_sec",
                "ratio",
                "rank",
                "eligible",
                "best_utc",
                "best_ratio",
            ]
        )
        for n in (5, 10, 20, 30):
            m, c = map(np.array, zip(*(windows(trace, n) for trace in traces)))
            for mask in [[0], [1], [2], [0, 1], [0, 1, 2]]:
                for minimum in (3.3, 5.3):
                    out.writerows(rank(m[mask], c[mask], n, [AXES[i] for i in mask], minimum))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    run(parser.parse_args().cache)
