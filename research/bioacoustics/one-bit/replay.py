"""Rebuild one month of packed pulse data and check six clip rankings against the public tables."""

import argparse
import csv
import hashlib
import json
import zlib
from datetime import UTC, datetime, timedelta
from math import comb
from pathlib import Path
from urllib.request import Request, urlopen

import mseedlib
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.signal import butter, resample_poly, sosfilt
from scipy.signal.windows import tukey

HERE = Path(__file__).resolve().parent
ORIGIN = datetime(2022, 10, 1, tzinfo=UTC)
HOURS = 744
BUDGETS = (5, 10, 20)
LABELS = "https://anonymous.4open.science/api/repo/WhaleSeg-2B13/file/data/processed_annotations/all_annotations_all_SNR.csv"
LABEL_HASH = "7cebbc4350e3add6572d1459b5e0edf56948da921d1c384a9ee35a4d0ce069ca"
MANIFESTS = {
    "CDH": "7803df261426bfb3a0a24bacbaa035cbfe3f8fef3a070e0e5c35e6e9f326886c",
    "CHZ": "d84bea1e17d125649ed2e61e940b7d7cd9bf600ff3a18fe7aac768b342058e87",
}
FILTER = butter(3, [15, 27], fs=100, btype="bandpass", output="sos")


def rows(name):
    with (HERE / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def source(path, url, expected, fetch):
    if not path.exists() and fetch:
        print("Downloading", path.name, flush=True)
        request = Request(
            url, headers={"User-Agent": "Grokagora-Bioacoustics/1.0 (+https://grokagora.com)"}
        )
        with urlopen(request, timeout=120) as stream:
            raw = stream.read(16 * 1024**2)
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"{path.name} has changed at source")
        with path.open("xb") as f:
            f.write(raw)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected digest for {path.name}")
    return path


def audio(folder, channel, fetch):
    manifest = (HERE / f"{channel}-sources.json").read_text()
    assert hashlib.sha256(manifest.encode()).hexdigest() == MANIFESTS[channel]
    chunks = json.loads(manifest)
    assert len(chunks) == HOURS // 6
    previous = None
    samples = np.empty(5400001, dtype=np.int32)
    for i, item in enumerate(chunks):
        start = ORIGIN + timedelta(hours=6 * i)
        assert item["file"] == start.strftime("%Y%m%dT%H.mseed")
        path = source(folder / channel / item["file"], item["url"], item["sha256"], fetch)
        timestamp = int(start.timestamp()) * 1_000_000_000
        offset = 0
        with mseedlib.MS3RecordReader(str(path), unpack_data=True) as records:
            for record in records:
                assert record.sourceid == "FDSN:4U_SJO03__" + "_".join(channel)
                assert record.samprate == 250 and record.sampletype == "i"
                assert record.starttime == timestamp + 4_000_000 * offset
                end = offset + record.numsamples
                assert record.endtime == timestamp + 4_000_000 * (end - 1)
                samples[offset:end] = record.np_datasamples
                offset = end
        # The archive repeats the last sample at the beginning of the next chunk.
        assert offset == len(samples) and (previous is None or previous == samples[0])
        previous = samples[-1]
        yield from samples[:-1].reshape(6, 720, 1250)


def controls(x):
    magnitude = abs(np.fft.rfft(x * tukey(500, 0.06)))
    floor = np.maximum(1e-20, 1e-6 * np.median(magnitude, axis=(1, 2), keepdims=True))
    power = (magnitude / np.maximum(floor, np.median(magnitude, axis=1, keepdims=True))) ** 2
    whitened = power[..., 75:151].mean(-1) / (1 + power[..., 50:201].mean(-1))
    frames = sliding_window_view(x, 100, axis=-1)
    hann = abs(np.fft.rfft(frames[..., ::20, :] * np.hanning(100))) ** 2
    energy = hann[..., 15:31].sum(-1).max(-1)
    side = np.maximum(hann[..., 10:16].mean(-1), hann[..., 35:41].mean(-1))
    flanks = (hann[..., 18:26].mean(-1) / np.maximum(side, floor**2)).max(-1)
    hamming = abs(np.fft.rfft(frames[..., ::50, :] * np.hamming(100))) ** 2
    psd = sliding_window_view(hamming, 3, axis=-2).mean(-1)
    noise = psd[..., np.r_[10:16, 30:41]].mean(-1)
    welch = (psd[..., 15:27].mean(-1) / np.maximum(noise, 1e-40 / 3)).max(-1)
    return np.stack((whitened, energy, flanks, welch)).reshape(4, 720)


def encode(folder, channel, fetch):
    hourly = rows(f"{channel}-bytes.csv")
    assert len(hourly) == HOURS
    payload = bytearray()
    scores = []
    for i, (row, raw) in enumerate(zip(hourly, audio(folder, channel, fetch), strict=True)):
        assert int(row["hour"]) == i and datetime.fromisoformat(row["utc"]) == ORIGIN + timedelta(
            hours=i
        )
        x = resample_poly(raw.astype(float) / 2**31, 2, 5, axis=1).reshape(12, 60, 500)
        y = sosfilt(FILTER, x, axis=-1)
        scale = np.mean(abs(y[..., 10:]), axis=(1, 2), keepdims=True)
        flags = y > 2.5 * np.maximum(scale, 1e-20)
        packed = np.packbits(flags, bitorder="big").tobytes()
        assert len(packed) == 45000 and int(row["bits_set"]) == flags.sum()
        assert hashlib.sha256(packed).hexdigest() == row["sha256"], i
        payload.extend(packed)
        scores.append(controls(x))
        if (i + 1) % 120 == 0:
            print(channel, i + 1, "hours verified", flush=True)
    return payload, dict(
        zip(("power", "energy", "flanks", "welch"), np.stack(scores, axis=1), strict=True)
    )


def bit_scores(packed):
    bits = np.unpackbits(packed).reshape(720, 500).astype(np.int8)
    base = bits[:, 11:481]
    changes = np.zeros_like(base)
    for lag, weight in enumerate((-1, 2, 2, -1, -2, -1, 1, 1, 0, -1), start=1):
        changes += weight * (base ^ bits[:, 11 + lag : 481 + lag])
    # Each window combines nine successive ten-sample groups.
    totals = np.stack((changes, base)).reshape(2, 720, 47, 10).sum(-1, dtype=np.int32)
    windows = sliding_window_view(totals, 9, axis=-1).sum(-1, dtype=np.int64)
    return 100000 * windows.max(-1) + windows.sum(-1)


def unpack(folder, channel, payload, scores):
    row = next(r for r in rows("timing.csv") if r["stream"] == channel)
    assert hashlib.sha256(payload).hexdigest() == row["raw_payload_sha256"]
    path = folder / ("pressure.dat" if channel == "CDH" else "vertical.dat")
    if not path.exists():
        with path.open("xb") as f:
            f.write(zlib.compress(payload))
    decoder = zlib.decompressobj()
    with path.open("rb") as f:
        raw = decoder.decompress(f.read(len(payload) + 1), len(payload) + 1)
        assert decoder.eof and not decoder.unused_data and not f.read(1) and raw == payload
    packed = np.frombuffer(raw, dtype=np.uint8).reshape(HOURS, 45000)
    scores["bits"], scores["density"] = np.stack([bit_scores(h) for h in packed], axis=1)
    digest = hashlib.sha256(scores["bits"].astype("<i8").tobytes()).hexdigest()
    assert digest == row["raw_scores_sha256"]
    print(channel, len(raw), "packed bytes. Scores SHA-256", digest, flush=True)


def queues(channel, scores):
    seals = {(r["method"], int(r["budget"])): r for r in rows(f"{channel}-seals.csv")}
    ties = np.random.default_rng(20261216).permutation(HOURS * 708).reshape(HOURS, 708)
    masks = {}
    for method, values in scores.items():
        assert values.shape == (HOURS, 720) and np.isfinite(values).all()
        ranks = np.lexsort((ties, -values[:, 12:])).argsort(axis=1)
        for pct in BUDGETS:
            mask = np.zeros_like(values, dtype=bool)
            mask[:, 12:] = ranks < (708 * pct + 99) // 100
            row = seals[method, pct]
            assert int(row["selected"]) == mask.sum()
            assert hashlib.sha256(mask.tobytes()).hexdigest() == row["sha256"], (method, pct)
            masks[method, pct] = mask.ravel()
    return masks


def marks(path):
    intervals = set()
    stop = ORIGIN + timedelta(hours=HOURS)
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            a, b = (datetime.fromisoformat(row[k + " Time (UTC)"]) for k in ("Begin", "End"))
            if a < stop and b > ORIGIN and b > a:
                assert row["Note type"] in ("A", "B") and b - a < timedelta(minutes=1)
                intervals.add((a, b))
    # No interval can extend past the first excluded minute of its next hour.
    us = timedelta(microseconds=1)
    clipped = []
    for a, b in sorted(intervals):
        start = (a - ORIGIN) // us
        hour = max(0, start // 3600000000)
        left = max(start, hour * 3600000000 + 60000000)
        right = min((b - ORIGIN) // us, (hour + 1) * 3600000000)
        if left < right:
            clipped.append((left, right))
    return np.array(clipped, dtype=np.int64).T


def grade(channel, masks, notes):
    table = {
        (r["method"], int(r["budget"])): r
        for r in rows("october.csv")
        if r["channel"] == channel and r["scope"] == "month"
    }
    a, b = notes
    clip = 5000000
    first, last = a // clip, (b - 1) // clip
    width = last - first + 1
    ids = first[:, None] + np.arange(width.max())
    overlap = np.maximum(
        0, np.minimum(b[:, None], (ids + 1) * clip) - np.maximum(a[:, None], ids * clip)
    )
    ids = np.minimum(ids, last[:, None])
    labelled = np.unique(ids)
    for pct in BUDGETS:
        ref = masks["bits", pct]
        original = (ref[ids] & (overlap > 0)).any(axis=1)
        k = (708 * pct + 99) // 100
        expected = sum(1 - comb(708 - k, int(m)) / comb(708, int(m)) for m in width)
        for (method, budget), mask in masks.items():
            if budget != pct:
                continue
            heard = (mask[ids] * overlap).sum(axis=1)
            hit = heard > 0
            row = table[method, pct]
            result = {
                "annotations": len(a),
                "selected": mask.sum(),
                "any": hit.sum(),
                "half": (heard * 2 >= b - a).sum(),
                "complete": (heard == b - a).sum(),
                "center": mask[(a + b) // (2 * clip)].sum(),
                "both": (original & hit).sum(),
                "shared_clips": (ref & mask).sum(),
                "labelled": len(labelled),
                "labelled_selected": mask[labelled].sum(),
            }
            for field, value in result.items():
                assert value == int(row[field]), (method, pct, field, value)
            assert abs(float(row["random_expected"]) - expected) < 1e-7
            print(
                f"{channel} {pct}% · {method} {hit.sum():,} · {result['both']:,} shared with bits"
            )


def replay(folder, channel, fetch):
    (folder / channel).mkdir(exist_ok=True, parents=True)
    payload, scores = encode(folder, channel, fetch)
    unpack(folder, channel, payload, scores)
    masks = queues(channel, scores)
    labels = source(folder / "all.csv", LABELS, LABEL_HASH, fetch)
    grade(channel, masks, marks(labels))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable the comparison checks.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "folder",
        type=Path,
        help="Directory with all.csv and channel-specific miniSEED subdirectories",
    )
    parser.add_argument("--channel", choices=MANIFESTS, default="CDH")
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Download missing inputs (1.46 GB for CDH or 0.81 GB for CHZ)",
    )
    args = parser.parse_args()
    replay(args.folder, args.channel, args.fetch)
