# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Measure the 4 Hz and 8 Hz peaks in the fixed set of S15 windows."""

import csv
import hashlib
import io
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from obspy import UTCDateTime, read
from scipy.signal import periodogram

ROOT = Path(__file__).parent
URL = "https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-apollo_pse/data/xa/continuous_waveform/s15/"
SAMPLE = "a7cb71270ebb43ae5180cb4e82a57fa3fd723133dc23c914127c23e24dac74f1"
HEADER = ("day", "shz_sha256", "att_sha256", "day_frames", "window_frames", "peak4_db", "peak8_db", "status")


def record(day, channel):
    year, n = day.split("-")
    name = f"xa.s15..{channel}.{year}.{n}.0.mseed"
    data = subprocess.check_output(
        ["curl", "-fsSL", "--retry", "2", "--max-time", "75", URL + f"{year}/{n}/{name}"])
    stream = read(io.BytesIO(data), format="MSEED")
    if len(stream) != 1 or stream[0].stats.channel != channel.upper():
        raise ValueError(f"{day} {channel} unexpected structure")
    return stream[0], hashlib.sha256(data).hexdigest()


def levels(day, shz, att):
    midnight = UTCDateTime(datetime.strptime(day, "%Y-%j"))
    valid = att.data != -1
    clock = att.times(reftime=midnight)[valid]
    offset = att.data[valid] - midnight.timestamp - clock
    usable = shz.data != -1
    t = shz.times(reftime=midnight)[usable]
    t += np.interp(t, clock, offset)
    gaps = np.diff(t)
    if gaps.min() <= 0:
        raise ValueError(f"Non-monotone UTC in {day}")
    hz = np.arange(53 * 86400) / 53
    x = np.interp(hz, t, shz.data[usable])
    ok = np.ones(8640, dtype=bool)
    ok[0] = t[0] <= 0
    ok[-1] = t[-1] >= hz[-1]
    for j in np.flatnonzero(gaps > 0.1):
        a = max(0, int(np.floor(t[j] / 10)))
        b = int(np.ceil(t[j+1] / 10))
        ok[a:b] = False
    f, p = periodogram(x.reshape(-1, 530), fs=53, window="hann")
    values = np.column_stack([p[:, (f >= lo) & (f <= hi)].sum(1)
                              for lo, hi in ((3.7, 4.3), (7.7, 8.3))])
    values[~ok] = np.nan
    return values, ok


def measure(row):
    day = row["day"]
    try:
        x, hx = record(day, "shz")
        att, ha = record(day, "att")
    except subprocess.CalledProcessError:
        return day, "", "", "", "", "", "", "unavailable"
    power, ok = levels(day, x, att)
    a, b = [int(row[k]) // 10 for k in ("begin_s", "end_s")]
    valid = ok.sum(), ok[a:b].sum()
    if 2*valid[0] < len(ok) or 2*valid[1] < b-a:
        return day, hx, ha, *valid, "", "", "gaps"
    peaks = 10*np.log10(np.nanmax(power[a:b], axis=0)/np.nanmedian(power, axis=0))
    return day, hx, ha, *valid, *(f"{v:.6f}" for v in peaks), "ok"


def main():
    data = (ROOT / "sample.csv").read_bytes()
    if hashlib.sha256(data).hexdigest() != SAMPLE:
        raise ValueError("Selected windows have changed")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEADER)
    for row in csv.DictReader(io.StringIO(data.decode("ascii"))):
        writer.writerow(measure(row))
        sys.stdout.flush()


if __name__ == "__main__":
    main()
