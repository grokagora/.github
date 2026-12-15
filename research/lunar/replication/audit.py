# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Audit ATT timing, repeated raw data and independent single-trace correlations."""

import argparse
from datetime import datetime

import numpy as np
from obspy import UTCDateTime, read
from scipy.signal import butter, sosfiltfilt

from coda import rows
from fetch import CACHE, ROOT, TRAINING
from run import save
from signal_a7 import CHANNELS, RATE, seconds, trace

WINDOWS = ((120, 600), (660, 1140))


def targets():
    with_labels = [r for r in rows("search_catalog.csv") if r["pass_screen"] == "1"]
    coda = {(r["day"], r["anchor_s"]) for r in rows("coda.csv") if r["pass_coda"] == "1"}
    extras = [r for r in rows("earlier/results.csv") if r["kind"] == "unlisted"]
    for row in [*with_labels, *rows("picks.csv"), *extras]:
        if ((row["day"], row["anchor_s"]) in coda or float(row["screen"]) >= 8
                or row.get("four_stations") == "1"):
            yield row["day"], float(row["anchor_s"])


def observed(day, station, channel, anchor):
    clock = trace(day, station, "att")
    record = trace(day, station, channel)
    if clock is None or record is None:
        return None
    epoch = UTCDateTime(datetime.strptime(day, "%Y-%j"))
    valid = clock.data != -1
    true = clock.data[valid] - epoch.timestamp
    nominal = clock.times(reftime=epoch)[valid]
    times = record.times(reftime=epoch)
    times += np.interp(times, nominal, true - nominal)
    time = times - anchor
    ix = (time >= 90) & (time < 1170)
    if ix.sum() < 2:
        return None
    subset = time[ix]
    raw = record.data[ix]
    filter_grid = np.arange(90 * RATE, 1170 * RATE) / RATE
    present = raw != -1
    if present.sum() < 2:
        return None
    x = np.interp(filter_grid, subset[present], raw[present])
    band = butter(4, [0.42, 1.15], fs=RATE, btype="bandpass", output="sos")
    y = sosfiltfilt(band, x)
    return subset, raw, true - anchor, y, record.stats.location


def audit(day, anchor):
    key = TRAINING[0]
    for station in CHANNELS:
        for ch in CHANNELS[station]:
            data = observed(day, station, ch, anchor)
            if data is None:
                continue
            time, raw, clock, y, mode = data
            _, _, _, ref, ref_mode = observed(key[:8], station, ch, seconds(key))
            for start, end in WINDOWS:
                ix = (time >= start) & (time < end)
                samples = raw[ix]
                if not len(samples):
                    continue
                clip = (samples == 0) | (samples == 1023)
                att = clock[(clock >= start) & (clock < end)]
                gaps = np.diff(np.r_[start, att, end])
                win = slice((start - 90) * RATE, (end - 90) * RATE)
                valid = (time >= start) & (time < end) & (raw != -1)
                clean = (time >= start) & (time < end) & (raw > 0) & (raw < 1023)
                mask = np.ones(len(y), bool)
                # Omit 10 s either side of any missing or clipped sample.
                for t in time[ix & ~clean]:
                    i = round((t - 90) * RATE)
                    mask[i - 10 * RATE:i + 10 * RATE + 1] = False
                n = mask[win].sum()
                rho = ""
                if mode == ref_mode and n >= RATE * 60 and np.max(gaps) <= 2.61:
                    r = np.corrcoef(ref[win][mask[win]], y[win][mask[win]])[0, 1]
                    rho = f"{r:.6f}"
                yield (day, f"{anchor:.3f}", station, ch, mode, start, len(samples),
                       len(samples) - valid.sum(), clip.sum(), f"{gaps.max():.4f}",
                       f"{n / RATE:.3f}", rho)


def duplication(selections):
    # Compare complete 30 s raw MHZ snippets against all other cached study days.
    manifests = (ROOT / "sha256.txt", ROOT / "earlier/sha256.txt")
    filenames = [line.split()[1] for p in manifests for line in p.read_text().splitlines()]
    for station in ("12", "15", "16"):
        segments = {}
        for day, anchor in selections:
            record = observed(day, station, "mhz", anchor)
            if record is None:
                continue
            time, raw, *_ = record
            samples = []
            for start, end in WINDOWS:
                for t in range(start, end, 30):
                    x = raw[(time >= t) & (time < t + 30)]
                    if len(x) >= 190 and np.ptp(x) > 0 and min(x) >= 0:
                        samples.append(x.astype("<i2").tobytes())
            segments[day, anchor] = samples
        days = 0
        matches = {key: 0 for key in segments}
        for filename in filenames:
            if not filename.startswith(f"xa.s{station}.") or ".mhz." not in filename:
                continue
            days += 1
            date = "-".join(filename.split(".")[4:6])
            stream = read(str(CACHE / filename), format="MSEED")
            for tr in stream:
                raw = tr.data.astype("<i2").tobytes()
                for key, samples in segments.items():
                    if date != key[0]:
                        matches[key] += sum(x in raw for x in samples)
        for key, samples in segments.items():
            yield key[0], f"{key[1]:.3f}", station, len(samples), days - 1, matches[key]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    selections = list(targets())
    header = ("day", "anchor_s", "station", "channel", "mode", "start_s", "samples", "missing",
              "rail", "max_att_step_s", "retained_s", "rho_counts")
    output = [row for key in selections for row in audit(*key)]
    save("audit.csv", header, output, args.check)
    save("duplicates.csv", ("day", "anchor_s", "station", "snippets", "other_files", "hits"),
         duplication(selections), args.check)


if __name__ == "__main__":
    main()
