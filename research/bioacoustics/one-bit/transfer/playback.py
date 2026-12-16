"""Reproduce the symmetric playback vote on marked five-second clips from raw archives."""

import argparse
import csv
import hashlib
import io
import sys
import tarfile
import zipfile
from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy import signal

TARS = (
    "825c7a2e188f2b4137df09f0670b22a34a838d5dc419cc7354d54d782555830d",
    "3cae115192fd0d335e9879ccd0d527a7893dade7fd8f4c68df916307d806325a",
)
WAVS = "93bcdb0c471d623f9b69bf90db96fae2d18b1bb45da9d240b62702bdad66f38f"
LABELS = "7cebbc4350e3add6572d1459b5e0edf56948da921d1c384a9ee35a4d0ce069ca"
HOURS = "a2873d61189c3e52cf0831c3616fdb666f9d7709d3d8d89499406a8de94b5b83"
US = timedelta(microseconds=1)
WIDTH = 5_000_000


def verify(path, expected):
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")


def audio(data):
    import soundfile as sf

    x, rate = sf.read(io.BytesIO(data))
    if rate != 250 or x.ndim != 1:
        raise ValueError("Expected 250 Hz mono")
    return x


def primary(directory):
    notes = defaultdict(set)
    for i, expected in enumerate(TARS):
        path = directory / f"train-0{i}.tar"
        verify(path, expected)
        with tarfile.open(path) as src:
            for item in src:
                name = Path(item.name)
                if name.parent.name == "annotations" and name.suffix == ".csv":
                    for row in csv.DictReader(
                        io.TextIOWrapper(src.extractfile(item), encoding="utf-8")
                    ):
                        if row["label"] in ("bp20", "bp20plus"):
                            key = name.stem, Path(row["file"]).stem
                            notes[key].add(
                                tuple(
                                    int(Decimal(row[k]) * 1_000_000)
                                    for k in ("start_s", "end_s")
                                )
                            )
                if name.suffix == ".flac":
                    dep = name.parent.name
                    intervals = notes.pop((dep, name.stem), ())
                    wave = audio(src.extractfile(item).read()) if intervals else ()
                    yield dep, intervals, wave
    if notes:
        raise ValueError("Unmatched annotations in training archives")


def extra(archive):
    prefix = "2026_BioDCASE_development_set/train"
    digest = hashlib.sha256()
    with zipfile.ZipFile(archive) as src:
        for dep in ("ballenyislands2015", "elephantisland2013", "elephantisland2014"):
            notes = defaultdict(set)
            table = src.read(f"{prefix}/annotations/{dep}.csv")
            digest.update(hashlib.sha256(table).digest())
            for row in csv.DictReader(io.StringIO(table.decode("utf-8-sig"))):
                if row["annotation"] not in ("bp20", "bp20plus"):
                    continue
                stem = Path(row["filename"]).stem
                start = datetime.strptime(stem, "%Y-%m-%dT%H-%M-%S_%f")
                notes[stem].add(
                    tuple(
                        (datetime.fromisoformat(row[k]) - start) // US
                        for k in ("start_datetime", "end_datetime")
                    )
                )
            for stem in sorted(notes):
                data = src.read(f"{prefix}/audio/{dep}/{stem}.wav")
                digest.update(hashlib.sha256(data).digest())
                yield dep, notes[stem], audio(data)
    if digest.hexdigest() != WAVS:
        raise ValueError("Unexpected ZIP annotations or marked WAVs")


def pressure(path, start):
    import mseedlib

    size = 6 * 900_000
    samples = np.empty(size, dtype="<i4")
    seen = np.zeros(size, dtype=bool)
    origin = int(start.timestamp()) * 1_000_000_000
    with mseedlib.MS3RecordReader(str(path), unpack_data=True) as src:
        for record in src:
            if (record.sourceid, record.samprate, record.sampletype) != (
                "FDSN:4U_SJO03__C_D_H",
                250,
                "i",
            ):
                raise ValueError(f"Unexpected pressure record in {path.name}")
            i, delta = divmod(record.starttime - origin, 4_000_000)
            j = i + record.numsamples
            if delta or i < 0 or j > size + 1 or seen[i:j].any():
                raise ValueError(f"Off-grid or duplicate samples in {path.name}")
            # FDSN may include one terminal sample from the next six-hour interval.
            samples[i:j] = record.np_datasamples[: min(j, size) - i]
            seen[i:j] = True
    if not seen.all():
        raise ValueError(f"Incomplete pressure block in {path.name}")
    return samples.reshape(6, -1)


def october(directory, labels):
    verify(labels, LABELS)
    origin = datetime(2022, 10, 1, tzinfo=UTC)
    notes = defaultdict(set)
    with labels.open(encoding="utf-8") as src:
        for row in csv.DictReader(src):
            a, b = (
                (datetime.fromisoformat(row[k + " Time (UTC)"]) - origin) // US
                for k in ("Begin", "End")
            )
            hour, offset = divmod(a, 720 * WIDTH)
            if a < b and 0 <= hour < 744:
                notes[hour].add((offset, offset + b - a))
    digest = hashlib.sha256()
    for block in sorted({h // 6 for h in notes}):
        start = origin + timedelta(hours=6 * block)
        wave = pressure(directory / start.strftime("%Y%m%dT%H.mseed"), start)
        for i, x in enumerate(wave):
            h = block * 6 + i
            if h in notes:
                digest.update(hashlib.sha256(x).digest())
                yield "SJO03", notes[h], x.astype(float) / 2**31
    if digest.hexdigest() != HOURS:
        raise ValueError("Decoded pressure samples differ from the study")


def response():
    # Bilinear frequency warping followed by the order-three analog prototype.
    lo, hi = np.tan(np.pi * np.array([0.15, 0.27]))
    w = np.tan(np.pi * np.arange(1, 512) / 1024)
    arg = (w * w - lo * hi) / (w * (hi - lo))
    return np.pad(1 / np.sqrt(1 + arg**6), (1, 1))


GAIN = response()


def peak(bits):
    out = np.zeros(len(bits))
    for a, b, n in ((30, 15, 225), (28, 16, 120), (24, 15, 90)):
        t = np.arange(n) / 100
        phase = 2 * np.pi * (a * t + (b - a) * t * t / (0.02 * n))
        atom = np.exp(-1j * phase) * signal.windows.tukey(n, alpha=0.5)
        atom /= np.linalg.norm(atom)
        z = signal.fftconvolve(bits, atom[None, ::-1], mode="same", axes=1)
        out = np.maximum(out, np.max(np.abs(z) ** 2, axis=1))
    return out.round(11)


def votes(intervals, x):
    n = len(x) // 1250
    marked = set()
    for a, b in intervals:
        lo, hi = max(12 * WIDTH, a), min(n * WIDTH, b)
        if lo < hi:
            marked.add((lo + hi) // (2 * WIDTH))
    # Keep whole normalization blocks, including the first minute where applicable.
    for block in sorted({i // 60 for i in marked}):
        start = 60 * block
        raw = x[1250 * start : 1250 * min(n, start + 60)].reshape(-1, 1250)
        wave = signal.resample_poly(raw, 2, 5, axis=1)
        y = np.fft.irfft(np.fft.rfft(wave, n=1024) * GAIN)[:, :500]
        threshold = 2.5 * max(np.mean(np.abs(y[:, 10:490])), 1e-20)
        idx = [j for j in range(len(y)) if start + j in marked]
        bits = y[idx] > threshold
        yield from np.sign(peak(bits) - peak(bits[:, ::-1])).astype(int)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(required=True)
    for source in (primary, extra, october):
        cmd = modes.add_parser(source.__name__)
        cmd.set_defaults(source=source)
        cmd.add_argument("archive" if source == extra else "directory", type=Path)
        if source == october:
            cmd.add_argument("labels", type=Path)
    args = vars(parser.parse_args())
    source = args.pop("source")
    tally = defaultdict(Counter)
    for site, intervals, x in source(**args):
        tally[site].update(votes(intervals, x))
    tally["total"] = sum(tally.values(), Counter())
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        ("deployment", "marked", "correct", "incorrect", "tied", "accuracy")
    )
    for site, c in tally.items():
        n = c.total()
        accuracy = f"{(c[1] + 0.5 * c[0]) / n:.12f}" if n else ""
        writer.writerow((site, n, c[1], c[-1], c[0], accuracy))


if __name__ == "__main__":
    main()
