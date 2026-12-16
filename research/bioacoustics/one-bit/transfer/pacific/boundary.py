"""Diagnose directional effects of clipping, resampling, offsets, and filtering."""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy import fft, signal

SEED = 20261216
BAND = signal.butter(3, (15, 27), fs=100, btype="bandpass", output="sos")
BANK = ((28, 16, 120), (24, 15, 90), (30, 15, 225))


@lru_cache
def templates(n):
    k = []
    for a, b, width in BANK:
        t = np.arange(width) / 100
        phase = 2 * np.pi * t * (a + (b - a) * t * 50 / width)
        w = signal.windows.tukey(width, 0.5) * np.exp(1j * phase)
        left = (width - 1) // 2
        k.append(
            (
                fft.fft(
                    w[::-1].conj() / np.linalg.norm(w), n=fft.next_fast_len(n + 224)
                ),
                slice(left, left + n),
            )
        )
    return k


def peaks(x):
    n = x.shape[1]
    spec = fft.fft(np.concatenate((x, x[:, ::-1])), n=fft.next_fast_len(n + 224))
    z = np.zeros((len(spec), n))
    for k, j in templates(n):
        temp = fft.ifft(spec * k)[:, j]
        np.maximum(z, temp.real**2 + temp.imag**2, out=z)
    return z


def stats(z, prefix):
    direct, back = np.split(z, 2)
    v = np.sign(direct.max(axis=1).round(11) - back.max(axis=1).round(11))
    return {
        f"{prefix}_{name}": np.count_nonzero(v == i)
        for name, i in zip(("right", "wrong", "tied"), (1, -1, 0), strict=True)
    }


def summarize(x, detail):
    z = peaks(x)
    row = stats(z, "full")
    if not detail:
        return row, None
    row.update(stats(z[:, 100:-100], "center"))
    row.update(stats(peaks(x[:, 100:-100]), "crop"))
    f, b = np.split(z.argmax(axis=1), 2)
    return row, np.stack([np.bincount(a, minlength=500) for a in (f, 499 - b)])


@lru_cache
def gain(n):
    return abs(signal.freqz_sos(BAND, worN=fft.rfftfreq(n, 0.01), fs=100)[1])


def filterwave(x, hour=False):
    if hour:
        n = fft.next_fast_len(x.size + 1024)
        return fft.irfft(fft.rfft(x.ravel(), n=n) * gain(n), n=n)[: x.size].reshape(
            x.shape
        )
    return fft.irfft(fft.rfft(x, n=1024) * gain(1024))[:, :500]


def affine(x):
    t = np.linspace(-1, 1, x.shape[-1])
    y = x - x.mean(axis=-1, keepdims=True)
    return y - np.sum(y * t, axis=-1, keepdims=True) * t / np.sum(t**2)


def down(x):
    return signal.resample_poly(x, 1, 2, axis=-1)


def transforms(raw, rng, detail):
    clip = down(raw)
    yield "original", filterwave(clip)
    yield "clip_dc", filterwave(down(raw - raw.mean(axis=1, keepdims=True)))
    stream = down(raw.ravel()).reshape(720, 500)
    yield "hour_resample", filterwave(stream)
    yield "hour_both", filterwave(stream, True)
    if not detail:
        return
    yield "hour_dc", filterwave(down(raw - raw.mean()))
    yield "clip_affine", filterwave(down(affine(raw)))
    yield "hour_affine", filterwave(down(affine(raw.ravel()).reshape(raw.shape)))
    yield "after_dc", filterwave(clip - clip.mean(axis=1, keepdims=True))
    spec = fft.rfft(raw)
    spec[:, 1:-1] = abs(spec[:, 1:-1]) * np.exp(
        2j * np.pi * rng.random(spec[:, 1:-1].shape)
    )
    yield "random_raw", filterwave(down(fft.irfft(spec)))
    other = down(raw[:, ::-1])
    yield "reverse_raw", filterwave(other)
    yield "reverse_decimator", filterwave(other[:, ::-1])


def inputs(source, station, channel, detail):
    if station == "synthetic":
        noise = np.random.default_rng(SEED).standard_normal((720, 1000))
        yield (
            channel,
            {"constant": np.ones_like(noise), "noise": noise, "offset": noise + 1000}[
                channel
            ],
        )
    else:
        hours = sorted((source / station / channel).glob("*.npy"))[
            :: 12 if detail else 1
        ]
        assert hours
        for p in hours:
            raw = np.load(p)
            assert raw.shape == (720, 1000) and raw.dtype == np.dtype("<i4")
            yield p.stem, raw.astype(float) / 2**31


def score(job):
    source, station, channel, detail = job
    rng = np.random.default_rng(SEED)
    hours = []
    hist = {}
    digest = sha256()
    for hour, raw in inputs(source, station, channel, detail):
        digest.update(hour.encode())
        digest.update(raw.tobytes())
        mu = abs(raw[12:].mean(axis=1))
        sd = raw[12:].std(axis=1)
        ratio = np.median(mu[sd > 0] / sd[sd > 0]) if np.any(sd > 0) else np.inf
        for key, y in transforms(raw, rng, detail):
            blocks = y.reshape(12, 60, 500)
            scale = np.maximum(
                abs(blocks[:, :, 10:-10]).mean(axis=(1, 2), keepdims=True), 1e-20
            )
            for mode, data in (
                ("wave", blocks / scale),
                ("bits", blocks > 2.5 * scale),
            ):
                row, h = summarize(data.reshape(720, 500)[12:], detail)
                hours.append(
                    {
                        "station": station,
                        "channel": channel,
                        "condition": key,
                        "method": mode,
                        "utc": hour,
                        "offset_ratio": ratio,
                        **row,
                    }
                )
                if h is not None:
                    hist[key, mode] = hist.get((key, mode), 0) + h
    print(station, channel, len(hours), "summaries", flush=True)
    return hours, hist, digest.hexdigest()


def write(path, rows):
    with path.open("w") as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def main(args):
    jobs = [
        (args.source, s, c, not args.complete)
        for s in ("AXBA1", "HYSB1")
        for c in ("HDH", "HHZ")
    ]
    if not args.complete:
        jobs = [
            (args.source, "synthetic", c, True) for c in ("constant", "noise", "offset")
        ] + jobs
    args.out.mkdir(exist_ok=True)
    days = []
    summary = []
    peaks_by_time = {}
    with ProcessPoolExecutor(args.workers) as pool:
        for records, hist, digest in pool.map(score, jobs):
            days.extend(records)
            for condition, method in sorted(
                {(r["condition"], r["method"]) for r in records}
            ):
                items = [
                    r
                    for r in records
                    if r["condition"] == condition and r["method"] == method
                ]
                row = {
                    k: items[0][k]
                    for k in ("station", "channel", "condition", "method")
                }
                row.update(
                    {
                        "hours": len(items),
                        "n": 708 * len(items),
                        "offset_ratio": np.median([r["offset_ratio"] for r in items]),
                        "input_sha256": digest,
                    }
                )
                for scope in ("full",) if args.complete else ("full", "center", "crop"):
                    for part in ("right", "wrong", "tied"):
                        key = scope + "_" + part
                        row[key] = sum(r[key] for r in items)
                    row[scope] = (
                        row[scope + "_right"] + row[scope + "_tied"] / 2
                    ) / row["n"]
                if hist:
                    H = hist[condition, method]
                    peaks_by_time[
                        "_".join([row["station"], row["channel"], condition, method])
                    ] = H
                    for k, v in zip(("forward", "backward"), H, strict=True):
                        row[k + "_mode"] = v.argmax()
                        row[k + "_fraction"] = v.max() / row["n"]
                        row[k + "_start"] = v[:100].sum() / row["n"]
                        row[k + "_end"] = v[-100:].sum() / row["n"]
                summary.append(row)
    write(args.out / "hours.csv", days)
    write(args.out / "counts.csv", summary)
    if peaks_by_time:
        np.savez_compressed(args.out / "centers.npz", **peaks_by_time)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--complete", action="store_true")
    main(parser.parse_args())
