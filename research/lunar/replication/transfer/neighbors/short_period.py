# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Audit the S16 short-period overlap and correlate the unmasked coda."""

import argparse
import hashlib
import subprocess

import numpy as np
from obspy import UTCDateTime, read
from scipy.signal import welch

from sensitivity import ANCHOR, DAY, save_local, signal_a7, template, trace
from survey import HERE

SP = ("https://service.iris.edu/fdsnws/dataselect/1/query?net=XA&sta=S16&loc=--&cha=SHZ"
      "&starttime=1975-11-01T00:00:00&endtime=1975-11-01T01:10:00&format=miniseed")
DIGEST = "069922a6f0ffa93e22cdd0f13101a27e626b2eac75f5b130a154b0fe2ba50873"


def minute_power():
    path = HERE / ".raw/sp16.mseed"
    if not path.exists():
        subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "75",
                        "--output", str(path), SP], check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S16 SHZ file changed")
    x, = read(str(path), format="MSEED")
    start = UTCDateTime("1975-11-01")
    clock = trace(DAY, "16", "att")
    valid = clock.data != -1
    base = clock.times(reftime=start)[valid]
    truth = clock.data[valid] - start.timestamp
    t = x.times(reftime=start)
    t += np.interp(t, base, truth - base)
    valid = x.data != -1
    series = np.interp(np.arange(69 * 60 * 53) / 53, t[valid], x.data[valid])
    for minute, samples in enumerate(series.reshape(69, -1)):
        f, power = welch(samples, fs=53, nperseg=530)
        bands = [power[(f >= lo) & (f < lo + 1)].sum() * .1 for lo in (.25, 2, 3.5, 7.5)]
        yield (minute, *(f"{v:.6f}" for v in bands))


def sensitivity():
    ref = template("16")
    data, bad = signal_a7.aligned(DAY, "16")
    start = round((ANCHOR + 660) * signal_a7.RATE)
    times = (start + np.arange(ref.shape[1])) / signal_a7.RATE
    y = data[:, start:start + len(times)]
    if np.any(bad[start:start + len(times)]):
        raise ValueError("Unusable S16 coda")
    # Keep a 20 s guard around the two short-period bursts seen in the minute scan.
    masks = {
        "full": np.ones(len(times), dtype=bool),
        "omit_end": times < 1660,
        "omit_both": (times < 1420) | ((times >= 1580) & (times < 1660)),
    }
    for name, mask in masks.items():
        scores = [np.corrcoef(a[mask], b[mask])[0, 1] for a, b in zip(ref, y, strict=True)]
        yield name, f"{mask.sum() / signal_a7.RATE:.3f}", *(f"{v:.6f}" for v in scores)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    header = ("minute", "hz_025_125", "hz_2_3", "hz_35_45", "hz_75_85")
    save_local("power.csv", header, minute_power(), args.check)
    save_local("masked.csv", ("selection", "seconds", "mh1", "mh2", "mhz"), sensitivity(), args.check)


if __name__ == "__main__":
    main()
