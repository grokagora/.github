"""Recompute the forward and backward Azores comparison from public miniSEED."""

import argparse
import csv
import hashlib
import json
from datetime import datetime
from math import comb
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
from mseedlib import MS3RecordReader
from scipy.signal import fftconvolve, resample_poly
from scipy.signal.windows import tukey

HERE = Path(__file__).resolve().parent
DAYS = (1, 3, 5, 7, 8, 10, 15)
LABELS = "https://anonymous.4open.science/api/repo/WhaleSeg-2B13/file/data/processed_annotations/all_annotations_all_SNR.csv"
LABEL_HASH = "7cebbc4350e3add6572d1459b5e0edf56948da921d1c384a9ee35a4d0ce069ca"


def source(folder, name, url, expected, fetch):
    path = folder / name
    if not path.exists() and fetch:
        print("Downloading", name, flush=True)
        request = Request(
            url,
            headers={
                "User-Agent": "Grokagora-Bioacoustics/1.0 (+https://grokagora.com)"
            },
        )
        with urlopen(request, timeout=120) as stream:
            raw = stream.read(32 * 1024**2)
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"{name} has changed at source")
        with path.open("xb") as f:
            f.write(raw)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected digest for {name}")
    return path


def audio(folder, fetch):
    chunks = json.loads((HERE / "sources.json").read_text())
    assert len(chunks) == 28
    for i, item in enumerate(chunks):
        hour = 6 * (i % 4)
        date = f"202212{DAYS[i // 4]:02}T{hour:02}"
        assert item["file"] == date + ".mseed"
        assert item["url"].startswith(
            "https://service.earthscope.org/fdsnws/dataselect/1/query?"
        )
        path = source(folder, item["file"], item["url"], item["sha256"], fetch)
        start = datetime.strptime(date + "Z", "%Y%m%dT%H%z")
        origin = int(start.timestamp()) * 1_000_000_000
        # FDSN includes the terminal sample. Each chunk contributes six half-open hours.
        samples = np.empty(5400001, dtype=np.int32)
        pos = 0
        with MS3RecordReader(str(path), unpack_data=True) as records:
            for record in records:
                assert record.sourceid == "FDSN:4U_SJO03__C_D_H"
                assert (
                    record.samprate == 250
                    and record.starttime == origin + 4000000 * pos
                )
                stop = pos + record.numsamples
                samples[pos:stop] = record.np_datasamples
                pos = stop
        assert pos == len(samples)
        yield from samples[:-1].reshape(-1, 60, 1250)


def kernel(start, end, size):
    t = np.arange(size) / 100
    phase = 2 * np.pi * (start * t + (end - start) * t**2 / (2 * size / 100))
    chirp = tukey(size, 0.5) * np.exp(1j * phase)
    return chirp[::-1].conj()[None, :] / np.linalg.norm(chirp)


BANK = [kernel(30, 15, 225), kernel(28, 16, 120), kernel(24, 15, 90)]


def score(x):
    spectrum = np.fft.rfft(x * tukey(500, 0.06))
    magnitude = abs(spectrum)
    floor = max(np.median(magnitude) * 1e-6, 1e-20)
    spectrum /= np.maximum(np.median(magnitude, axis=0), floor)
    wave = np.fft.irfft(spectrum)
    peaks = [abs(fftconvolve(wave, k, mode="same", axes=1)).max(axis=1) for k in BANK]
    return np.maximum.reduce(peaks) ** 2 / (
        1 + (abs(spectrum[:, 50:201]) ** 2).mean(axis=1)
    )


def rank(folder, fetch):
    scores = []
    for raw in audio(folder, fetch):
        x = resample_poly(raw.astype(float) / 2**31, 2, 5, axis=1)
        scores.append([score(x), score(x[:, ::-1])])
    scores = np.stack(scores, axis=1).reshape(2, 168, 720)
    ties = np.random.default_rng(20261216).permutation(168 * 708).reshape(168, 708)
    with (HERE / "azores-seals.csv").open() as f:
        seals = {
            (r["method"], int(r["budget"])): r["queue_sha256"]
            for r in csv.DictReader(f)
        }
    queues = {}
    for method, values in zip(("down", "reverse"), scores, strict=True):
        order = np.lexsort((ties, -values[:, 12:]))
        ranks = order.argsort(axis=1)
        for pct in (5, 10, 20):
            mask = np.zeros_like(values, dtype=bool)
            mask[:, 12:] = ranks < (708 * pct + 99) // 100
            assert hashlib.sha256(mask.tobytes()).hexdigest() == seals[method, pct]
            queues[method, pct] = mask
    return queues


def marks(path):
    intervals = set()
    with path.open() as f:
        for row in csv.DictReader(f):
            begin, end = [
                datetime.fromisoformat(row[key + " Time (UTC)"])
                for key in ("Begin", "End")
            ]
            if (begin.year, begin.month) != (2022, 12) or begin.day not in DAYS:
                continue
            assert row["Note type"] in ("A", "B") and end >= begin
            hour = DAYS.index(begin.day) * 24 + begin.hour
            a = (60 * begin.minute + begin.second) * 1000000 + begin.microsecond
            delta = end - begin
            length = delta.seconds * 1000000 + delta.microseconds
            assert not delta.days and length < 60000000
            left, right = max(a, 60000000), min(a + length, 3600000000)
            if right > left:
                intervals.add((hour, left, right))
    return np.array(sorted(intervals)).T


def replay(folder, fetch):
    folder.mkdir(exist_ok=True, parents=True)
    queues = rank(folder, fetch)
    h, a, b = marks(source(folder, "all.csv", LABELS, LABEL_HASH, fetch))
    first, last = a // 5000000, (b - 1) // 5000000
    with (HERE / "azores.csv").open() as f:
        table = {
            (r["method"], int(r["budget"])): r
            for r in csv.DictReader(f)
            if r["archive"] == "azores"
        }
    for pct in (5, 10, 20):
        hits = {}
        k = (708 * pct + 99) // 100
        expected = sum(
            1 - comb(708 - k, int(m)) / comb(708, int(m)) for m in last - first + 1
        )
        for key in ("down", "reverse"):
            mask = queues[key, pct]
            reached = np.zeros(len(h), dtype=bool)
            for offset in range(1 + int(max(last - first))):
                reached |= mask[h, np.minimum(first + offset, last)]
            hits[key] = reached
            row = table[key, pct]
            assert int(row["any"]) == reached.sum()
            assert int(row["annotations"]) == len(h)
            assert int(row["selected"]) == mask.sum()
            assert abs(float(row["random_expected"]) - expected) < 1e-7
        common = (hits["down"] & hits["reverse"]).sum()
        assert int(table["reverse", pct]["both"]) == common
        print(
            f"{pct}% review · {hits['down'].sum()} forward · {hits['reverse'].sum()} backward · {common} shared"
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable the comparison checks.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--fetch", action="store_true", help="Download missing public inputs (348 MB)"
    )
    args = parser.parse_args()
    replay(args.folder, args.fetch)
