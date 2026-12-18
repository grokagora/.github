# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Compare mixed radio audio level with short-period motion on the technical transcript clock."""

import argparse
import csv
import hashlib
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
AUDIO = "https://apollojournals.org/alsj/a15/a15a1640355.mp3"
SHA = "432c7f88e4bd5f43d180e5dcc7ed081853ab2422b2f4d4fe06d792d67020d2cf"
RATE = 8000


def read(cache):
    cache.mkdir(exist_ok=True, parents=True)
    file = cache / "a15a1640355.mp3"
    if not file.exists():
        subprocess.run(["curl", "-fsSL", "--retry", "3", AUDIO, "-o", file], check=True)
    if hashlib.sha256(file.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check audio version")
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", file, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"]
    )
    return np.frombuffer(raw, "<i2").astype(float) / 32768


def ranks(x):
    delta = x[:, None] - x
    return np.sum((delta > 0) + 0.5 * (delta == 0), axis=1)


def main(cache, voice):
    y = read(cache)
    with voice.open() as fp:
        rows = list(csv.DictReader(fp))
    t = np.array([60 * int(row["get"][4:6]) + int(row["get"][7:9]) for row in rows])
    sp = np.array([float(row["sp"]) for row in rows])
    count = np.array([row["counting"] == "1" for row in rows])
    # Approximate file times of the non-count turns at GET 164:09:33 and 164:17:30.
    scale = (870.5 - 360.5) / (1050 - 573)
    print("shift_s,count_dbfs,other_dbfs,spearman")
    for shift in range(-3, 4):
        starts = 360.5 + scale * (t - 573 + shift)
        db = np.array(
            [
                10 * np.log10(np.mean(y[round(s * RATE) : round((s + 10 * scale) * RATE)] ** 2))
                for s in starts
            ]
        )
        rho = np.corrcoef(ranks(sp), ranks(db))[0, 1]
        print(f"{shift},{np.median(db[count]):.2f},{np.median(db[~count]):.2f},{rho:.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--voice", type=Path, default=HERE / "voice.csv")
    args = parser.parse_args()
    main(args.cache, args.voice)
