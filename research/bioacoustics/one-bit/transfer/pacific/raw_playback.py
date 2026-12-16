"""Re-examine positive raw clips using the standalone replay's verified recordings."""

import argparse
import csv
import hashlib
import itertools
from pathlib import Path

import numpy as np
import playback
from boundary import peaks
from scipy import fft, signal

MODES = ("original", "clip_dc", "line", "symmetric_line", "symmetric_line_dc")
RULES = ("wave", "bits")


def down(raw, pad):
    return signal.resample_poly(raw, 2, 5, axis=1, padtype=pad)


def grids(raw):
    both = np.concatenate([raw, raw[:, ::-1]])
    centered = both - both.mean(axis=1, keepdims=True)
    yield down(both, "constant")
    yield down(centered, "constant")
    line = down(both, "line")
    yield line
    for base in (line, down(centered, "line")):
        x, y = np.split(base, 2)
        yield np.concatenate([(x + y[:, ::-1]) / 2, (y + x[:, ::-1]) / 2])


def marked_blocks(intervals, x):
    n = len(x) // 1250
    mask = np.zeros(n, bool)
    for a, b in intervals:
        lo, hi = max(a, 12 * playback.WIDTH), min(b, n * playback.WIDTH)
        if lo < hi:
            mask[(lo + hi) // (2 * playback.WIDTH)] = True
    for start in range(0, n, 60):
        keep = mask[start : start + 60]
        if keep.any():
            raw = x[start * 1250 : (start + len(keep)) * 1250].reshape(len(keep), 1250)
            yield raw, keep


def arrays(items):
    raw = np.vstack([item[0] for item in items])
    mask = np.concatenate([item[1] for item in items])
    regions = np.cumsum([0] + [len(item[1]) for item in items])
    s = raw[mask].std(axis=1)
    mu = abs(raw[mask].mean(axis=1))
    ratio = np.divide(mu, s, out=np.full_like(mu, np.nan), where=s > 0)
    out = np.empty((len(mu), len(MODES), len(RULES), 2), dtype=np.int8)
    for i, grid in enumerate(grids(raw)):
        if i >= 3:
            assert np.array_equal(grid[: len(raw)], grid[len(raw) :, ::-1])
        y = fft.irfft(fft.rfft(grid, n=1024) * playback.GAIN)[:, :500].reshape(
            2, len(raw), 500
        )
        z = np.empty_like(y)
        flags = np.empty_like(y, dtype=bool)
        for start, end in itertools.pairwise(regions):
            block = y[:, start:end]
            scale = np.maximum(
                abs(block[:, :, 10:-10]).mean(axis=(1, 2), keepdims=True), 1e-20
            )
            z[:, start:end] = block / scale
            flags[:, start:end] = block > 2.5 * scale
        if i >= 3:
            assert np.array_equal(flags[0], flags[1, :, ::-1])
        for j, data in enumerate((z, flags)):
            p = peaks(data[:, mask].reshape(-1, 500)).max(axis=1).round(11)
            forward, back = np.split(p, 2)
            v = np.sign(forward - back).reshape(2, len(mu)).T
            if i >= 3:
                assert np.array_equal(v[:, 0], -v[:, 1])
            out[:, i, j] = v
    return ratio, out


def collect(records):
    results = {}
    pending = []
    names = []

    def group():
        ratio, out = arrays(pending)
        count = 0
        for name, (_, mask) in zip(names, pending, strict=True):
            ix = slice(count, count + mask.sum())
            results[name].append((ratio[ix], out[ix]))
            count = ix.stop
        assert count == len(ratio)
        names.clear()
        pending.clear()

    for name, intervals, x in records:
        results.setdefault(name, [])
        for block in marked_blocks(intervals, x):
            pending.append(block)
            names.append(name)
            if len(pending) == 10:
                group()
    if pending:
        group()
    return results


def report(sites, path):
    archives = {"Antarctica": [k for k in sites if k != "SJO03"], "Azores": ["SJO03"]}
    out = []
    save = {}
    for site, keys in {**archives, **{k: [k] for k in sites}}.items():
        blocks = [item for k in keys for item in sites[k]]
        if blocks:
            ratio = np.concatenate([b[0] for b in blocks])
            votes = np.concatenate([b[1] for b in blocks])
        else:
            ratio = np.empty(0)
            votes = np.empty((0, len(MODES), len(RULES), 2), dtype="i1")
        if site in sites:
            save[f"{site}_ratio"] = ratio
            save[f"{site}_votes"] = votes
        valid = np.isfinite(ratio)
        for i, k in enumerate(MODES):
            for j, method in enumerate(RULES):
                vx, vr = votes[:, i, j].T
                base = votes[:, 0, j, 0]
                r = {
                    "scope": site,
                    "mode": k,
                    "method": method,
                    "n": len(vx),
                    "right": int((vx > 0).sum()),
                    "wrong": int((vx < 0).sum()),
                    "tied": int((vx == 0).sum()),
                    "reverse_mismatch": int((vx != -vr).sum()),
                    "zero_variance": int((~valid).sum()),
                    "vote_sha256": hashlib.sha256(vx.tobytes()).hexdigest(),
                }
                if valid.any():
                    r["dc_median"], r["dc_p95"], r["dc_max"] = np.quantile(
                        ratio[valid], [0.5, 0.95, 1]
                    )
                if len(vx):
                    r.update(
                        {
                            "accuracy": 0.5 + 0.5 * vx.mean(),
                            "reversed": 0.5 + 0.5 * vr.mean(),
                            "delta": 0.5 * (vx - base).mean(),
                            "improved": int((vx > base).sum()),
                            "worsened": int((vx < base).sum()),
                        }
                    )
                out.append(r)
    first, second = [
        r
        for r in out
        if r["scope"] in archives and r["mode"] == "original" and r["method"] == "bits"
    ]
    assert (first["right"], first["wrong"], first["tied"]) == (12353, 3361, 325)
    assert (second["right"], second["wrong"], second["tied"]) == (7534, 1899, 77)
    np.savez_compressed(path / "raw-votes.npz", **save)
    with (path / "raw-counts.csv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=out[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("primary", "extra", "october", "labels", "out"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    results = {}
    for source in (
        playback.october(args.october, args.labels),
        playback.primary(args.primary),
        playback.extra(args.extra),
    ):
        group = collect(source)
        print(
            list(group),
            sum(len(x) for x in group.values()),
            "positive blocks",
            flush=True,
        )
        assert not set(group) & set(results)
        results.update(group)
    report(results, args.out)
