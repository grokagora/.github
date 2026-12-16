"""Reconstruct the Antarctic clock challenge directly from the public recordings."""

import argparse
import csv
import tarfile
import zipfile
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from io import BytesIO, TextIOWrapper
from itertools import batched
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import upfirdn

CANDIDATES = "73da89d0da086984f2d91b7bfd2fb8b6daace85f2187775d4df3066945672e12"
EXPECTED = {
    "ranks.bin": "c5e5f69df07cd304aab3f3ca1b6570b3807d5dbdb62eb76d58738333cfd8e781",
    "patterns.txt": "086c5e29ace0b0c721e833dc5dc84dc86f0c7c9455364abdc95fe43c5d4f9122",
    "answers.csv": "07151bf960bcbf966a215503538cfc449d3195d0aefd858dc75719407d6d14f3",
    "order.csv": "b852fe9a9d06ec05d151c45a82d4624e328dfde11e6030675b88abe82996f2e2",
}
TARS = ("train-00.tar", "train-01.tar")
ZIP_ROOT = "2026_BioDCASE_development_set/train"
BALLENY = "ballenyislands2015"
BINS = 708
LOWPASS = np.kaiser(101, 5) * np.sinc(np.arange(-50, 51) / 5)
LOWPASS *= 2 / LOWPASS.sum()


def catalogue(path):
    if sha256(path.read_bytes()).hexdigest() != CANDIDATES:
        raise ValueError("candidate catalogue digest mismatch")
    with path.open(encoding="utf-8") as stream:
        return {
            (r["deployment"], r["file"]): (int(r["index"]), r["sha256"])
            for r in csv.DictReader(stream)
        }


def recordings(primary, extra, lookup):
    for name in TARS:
        with tarfile.open(primary / name, "r:") as archive:
            for entry in archive:
                if not entry.name.startswith("train/audio/") or not entry.name.endswith(
                    ".flac"
                ):
                    continue
                path = Path(entry.name)
                key = path.parent.name, path.stem
                if key in lookup:
                    yield *lookup[key], archive.extractfile(entry).read()
    with zipfile.ZipFile(extra) as archive:
        for (site, stem), metadata in lookup.items():
            if site == BALLENY:
                yield *metadata, archive.read(f"{ZIP_ROOT}/audio/{site}/{stem}.wav")


def response():
    # Prewarp the two edges before the third-order Butterworth bandpass transform.
    a, b = np.tan(np.pi * np.array([0.15, 0.27]))
    w = np.tan(np.pi * np.arange(1, 512) / 1024)
    freq = (w**2 - a * b) / (w * (b - a))
    return np.r_[0, (1 + freq**6) ** (-0.5), 0]


GAIN = response()


def calculate(job):
    index, expected, payload = job
    if sha256(payload).hexdigest() != expected:
        raise ValueError(f"recording {index} digest mismatch")
    with sf.SoundFile(BytesIO(payload)) as audio:
        if audio.samplerate != 250 or audio.channels != 1 or audio.frames < 900000:
            raise ValueError(f"unexpected audio format or length for recording {index}")
        x = audio.read(900000, dtype="float64").reshape(720, 1250)
    x -= x.mean(axis=1, keepdims=True)
    y = upfirdn(LOWPASS, x, up=2, down=5)[:, 10:510]
    z = np.fft.irfft(np.fft.rfft(y, n=1024) * GAIN)[:, :500].reshape(12, 60, 500)
    scale = np.maximum(1e-20, np.mean(abs(z[:, :, 10:490]), axis=(1, 2)))
    power = (np.mean(z**2, axis=2) / scale[:, None] ** 2).ravel()[12:]
    ordered = np.sort(power)
    # Twice the one-based midrank minus one, including tied values.
    rank = np.searchsorted(ordered, power, "left") + np.searchsorted(
        ordered, power, "right"
    )
    return index, rank


def ranks(args, lookup):
    out = np.zeros((len(lookup), BINS), dtype="<u2")
    with ProcessPoolExecutor(args.workers) as pool:
        for batch in batched(recordings(args.primary, args.extra, lookup), 32):
            for i, rank in pool.map(calculate, batch):
                if out[i].any() or rank.sum() != BINS**2:
                    raise ValueError(f"duplicate recording or invalid ranks at {i}")
                out[i] = rank
    if not out.all():
        raise ValueError("catalogue contains missing recordings")
    return out


def intervals(stream, site):
    for row in csv.DictReader(TextIOWrapper(stream, encoding="utf-8-sig")):
        if site == BALLENY:
            if row["annotation"] not in {"bp20", "bp20plus"}:
                continue
            stem = Path(row["filename"]).stem
            origin = datetime.strptime(stem, "%Y-%m-%dT%H-%M-%S_%f")
            start, end = [
                (datetime.fromisoformat(row[k]) - origin) // timedelta(microseconds=1)
                for k in ("start_datetime", "end_datetime")
            ]
        else:
            if row["label"] not in {"bp20", "bp20plus"}:
                continue
            stem = Path(row["file"]).stem
            start, end = [Decimal(row[k]) * 1_000_000 for k in ("start_s", "end_s")]
        left, right = max(start, 60_000_000), min(end, 3_600_000_000)
        if left < right:
            yield (site, stem), int((left + right) // 10_000_000) - 12


def picks(primary, extra, sites):
    for name in TARS:
        with tarfile.open(primary / name, "r:") as archive:
            for entry in archive:
                path = Path(entry.name)
                if (
                    path.parent.as_posix() == "train/annotations"
                    and path.stem in sites
                    and path.suffix == ".csv"
                ):
                    yield from intervals(archive.extractfile(entry), path.stem)
    with zipfile.ZipFile(extra) as archive:
        yield from intervals(
            archive.open(f"{ZIP_ROOT}/annotations/{BALLENY}.csv"), BALLENY
        )


def build(args):
    lookup = catalogue(args.candidates)
    power = ranks(args, lookup)
    masks = np.zeros_like(power, dtype=bool)
    for key, slot in picks(args.primary, args.extra, {site for site, _ in lookup}):
        if key in lookup:
            masks[lookup[key][0], slot] = True
    ids = np.flatnonzero(masks.any(axis=1))
    if len(ids) != 81 or masks.sum() != 5125:
        raise ValueError("unexpected manual annotation coverage")

    rng = np.random.default_rng(20261217)
    offsets = rng.integers(1, BINS, size=len(ids))
    order = rng.permutation(len(power))
    positions = {idx: j for j, idx in enumerate(order)}
    queries = []
    answers = ["recording,shift"]
    for i, offset in zip(ids, offsets, strict=True):
        pattern = "".join("1" if bit else "0" for bit in masks[i])
        queries.append(pattern[-offset:] + pattern[:-offset])
        answers.append(f"{positions[i]},{BINS - offset}")
    files = {
        "ranks.bin": power[order].tobytes(),
        "patterns.txt": ("\n".join(queries) + "\n").encode(),
        "answers.csv": ("\n".join(answers) + "\n").encode(),
        "order.csv": ("source_index\n" + "".join(f"{i}\n" for i in order)).encode(),
    }
    for name, payload in files.items():
        if sha256(payload).hexdigest() != EXPECTED[name]:
            raise ValueError(f"{name} reconstruction differs")
    args.out.mkdir(parents=True, exist_ok=True)
    for name, payload in files.items():
        with (args.out / name).open("xb") as stream:
            stream.write(payload)
        print(f"{EXPECTED[name]}  {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("primary", "extra", "candidates", "out"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--workers", type=int, default=3)
    build(parser.parse_args())
