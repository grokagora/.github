# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Predict LSG alignments using the two screening stations only."""

import argparse
import sys
from datetime import datetime
from functools import lru_cache

from obspy import UTCDateTime, read

from sources import CACHE, HERE, TAPES

sys.path.insert(0, str(HERE.parent))
import classify
from classify import RATE, STATIONS, compare, records, save, seconds, signal_a7, window


@lru_cache(maxsize=2)
def daily(group, day):
    if day == "1976-156":
        return classify.daily(group, day)
    if day == "1976-101" or day == "1977-147":
        return classify.daily(group, day)
    start = UTCDateTime(datetime.strptime(day, "%Y-%j"))
    return read(str(CACHE / f"{group}-{day}.mseed"), format="MSEED",
                starttime=start + 10, endtime=start + 86390)


def trace(day, station, channel):
    if day not in {k[:8] for k in TAPES}:
        return classify.trace(day, station, channel)
    stream = daily("screen" if station in STATIONS else "followup", day)
    selected = stream.select(station="S" + station, channel=channel.upper())
    return selected[0] if len(selected) == 1 else None


def predictions():
    signal_a7.trace = trace
    signal_a7.CHANNELS = {s: ("mh1", "mh2") for s in STATIONS}
    ref = classify.reference("1975-249-1744")
    for key in TAPES:
        pair = records(key[:8])
        t = seconds(key) * RATE
        result = compare((window(pair, t, 120), window(pair, t, 660)), ref)
        if result is None:
            yield key, "", "", "", "", "", 0
            continue
        lag, sign, e15, e16, l15, l16, score = result
        yield (key, f"{lag:.3f}", sign, f"{(e15+e16)/2:.8f}", f"{(l15+l16)/2:.8f}",
               f"{seconds(key)-lag:.3f}", int(score >= .06))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("families/gravity/predictions.csv", ("event", "lag_s", "sign", "early", "late",
                                             "aligned_s", "eligible"), predictions(), args.check)
