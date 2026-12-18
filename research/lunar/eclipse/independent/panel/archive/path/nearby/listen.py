"""Play ten minutes of the short-period instrument at 32 times real speed."""

import argparse
import csv
import io
import sys
import wave

import numpy as np
from motion import HERE, stamp, table
from pause import scan
from pulls_check import SP_WORDS, seismic, series

START = 9 * 3600 + 43 * 60
RATE = 8000
SPEED = 32


def render(source, check):
    t, sp, _ = series(source)
    if np.max(np.diff(t)) > 0.605:
        raise ValueError("Interrupted recording")
    # Place words at their nominal offsets in a frame. Only the absent slots
    # and samples between consecutive recorded positions need interpolation.
    sample_times = (t[:, None] + (np.array(SP_WORDS) - 1) / 106).ravel()
    x = START + np.arange(600 * RATE // SPEED) * SPEED / RATE
    y = np.interp(x, sample_times, sp.ravel())
    y -= y.mean()
    y *= 26000 / np.max(abs(y))
    ramp = np.linspace(0, 1, RATE // 100)
    y[: len(ramp)] *= ramp
    y[-len(ramp) :] *= ramp[::-1]
    audio = io.BytesIO()
    with wave.open(audio, "wb") as w:
        w.setparams((1, 2, RATE, len(x), "NONE", "not compressed"))
        w.writeframes(np.rint(y).astype("<i2").tobytes())
    file = HERE / "core.wav"
    if check:
        if file.read_bytes() != audio.getvalue():
            raise ValueError("Playback changed")
    else:
        file.write_bytes(audio.getvalue())
    t, metrics = seismic(source)
    starts = np.arange(START, START + 600)
    scores, _ = scan(t, metrics["SP"], starts, 10, 0.8)
    rows = [[stamp(s), (s - START) / SPEED, round(v, 3)] for s, v in zip(starts, scores, strict=True)]
    table(rows, "core.csv", "utc audio_s forward_10s", check)
    used = sp[(t >= START) & (t < START + 600)]
    print("Limits", ((used == 0) | (used == 1023)).sum(), "of", used.size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    sys.path[:0] = [str(HERE.parents[1]), str(HERE.parent)]
    with (HERE.parent / "ignitions.csv").open() as fp:
        source = next(r for r in csv.DictReader(fp) if r["site"] == "15")
    render(source, parser.parse_args().check)
