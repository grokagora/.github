"""Rebuild two frozen Antarctic model predictions from only a public binary index."""

import argparse
import hashlib
import math
import zlib
from pathlib import Path

import numpy as np
from scipy import fft

INDEX = "330ed1bce49ce4b276f58b0bf5bcb5c484fb905e1affd005e8fe8b92c3807db7"
BITS = "45519a94b2a7d48fb3a5040711b77a9b0428462aa018971ecbc3e6ce4fe87906"
MODELS = {"clip": 50, "context": 62}
FREQUENCIES = np.arange(15, 28)
DELTA = np.array([-3, -2, -1, 1, 2, 3])
HOURS = 744
CLIPS = 720
START = 12
SEED = 20261216
FROZEN = {
    "binary_clip": "bb5c9d4faf46d2eb43caca58735b6dd5cbb8c8d734efc6ac774a6f65869a6e35",
    "binary_context": "3c96444be4826b39a81ef3a9c8675a3de9faf2acaedb20a7aae520c40ea65b99",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    compressed = path.read_bytes()
    assert len(compressed) == 4412181 and digest(compressed) == INDEX
    packed = zlib.decompress(compressed)
    assert len(packed) == 33480000 and digest(packed) == BITS
    return np.frombuffer(packed, dtype=np.uint8).reshape(HOURS, 45000)


def windows(records, engine):
    # Samples run from the high bit to the low bit. Neighboring clips can share a byte.
    bits = np.unpackbits(records).reshape(-1, 500)
    taper = np.hanning(100)
    frames = bits[:, np.arange(100) + np.arange(0, 401, 20)[:, None]] * taper
    if engine == "direct":
        frames = np.ascontiguousarray(frames)
        phase = 2 * np.pi * np.outer(np.arange(100), FREQUENCIES) / 100
        cosine = np.einsum("ijk,kl->ijl", frames, np.cos(phase))
        sine = np.einsum("ijk,kl->ijl", frames, np.sin(phase))
        return cosine**2 + sine**2
    z = (np.fft.rfft if engine == "numpy" else fft.rfft)(frames, axis=2)[:, :, 15:28]
    return np.square(np.abs(z))


def summarize(power):
    n = len(power)
    data = np.empty((n, 50), dtype=np.float32)
    total = np.sum(power, axis=2)
    guarded = total.clip(1e-16)
    norm = power / guarded[..., None]
    centroid = np.sum(power * FREQUENCIES, axis=2) / guarded
    focus = np.max(norm, axis=2)
    rows = np.arange(n)
    best = np.argmax(total, axis=1)
    left = (best - 2).clip(0)
    right = (best + 2).clip(max=20)
    data[:, 0] = np.log1p(total[rows, best])
    data[:, 1] = np.log1p(np.mean(total, axis=1))
    data[:, 2] = centroid[rows, best]
    data[:, 3] = focus[rows, best]
    data[:, 4] = centroid[rows, left] - centroid[rows, right]
    data[:, 5] = total[rows, best] / np.mean(guarded, axis=1)
    data[:, 6] = np.log1p(total[rows, left])
    data[:, 7] = np.log1p(total[rows, right])
    data[:, 8] = np.log1p(np.std(total, axis=1))
    data[:, 9] = np.mean(focus, axis=1)
    data[:, 10] = np.max(focus, axis=1)
    data[:, 11:24] = np.log1p(power[rows, best])
    data[:, 24:37] = np.log1p(np.max(power, axis=1))
    data[:, 37:50] = norm[rows, best]
    return data


def features(packed, engine):
    x = np.empty((HOURS, CLIPS, 62), dtype=np.float32)
    idx = (np.arange(CLIPS)[:, None] + DELTA).clip(0, CLIPS - 1)
    for start in range(0, HOURS, 5):
        group = x[start : start + 5]
        p = windows(packed[start : start + 5], engine)
        group[:, :, :50] = summarize(p).reshape(len(group), CLIPS, 50)
        neighbors = group[:, idx, :6]
        group[:, :, 50:56] = np.mean(neighbors, axis=2)
        group[:, :, 56:62] = np.max(neighbors, axis=2)
    assert np.isfinite(x).all()
    return x.reshape(-1, 62)


def scores(path, x, width):
    # Node decisions compare a recorded double threshold against a float feature.
    columns = np.ascontiguousarray(x[:, :width].T, dtype=np.float64)
    with np.load(path, allow_pickle=False) as archive:
        assert set(archive.files) == {"base", *(f"t{i}" for i in range(80))}
        logits = np.full(len(x), archive["base"].item())
        for t in range(80):
            tree = archive[f"t{t}"]
            assert 0 < len(tree) <= 29 and not tree["is_categorical"].any()
            pending = [(0, np.arange(len(x), dtype=np.int32))]
            visited = set()
            while pending:
                node, items = pending.pop()
                assert node not in visited
                visited.add(node)
                row = tree[node]
                if row["is_leaf"]:
                    logits[items] += row["value"]
                    continue
                feature = row["feature_idx"]
                assert 0 <= feature < width and np.isfinite(row["num_threshold"])
                low = columns[feature, items] <= row["num_threshold"]
                pending.append((row["left"], items[low]))
                pending.append((row["right"], items[~low]))
            assert len(visited) == len(tree)
    return np.fromiter((1 / (1 + math.exp(-v)) for v in logits), float, len(logits))


def masks(values):
    width = CLIPS - START
    ranks = np.random.default_rng(SEED).permutation(HOURS * width).reshape(HOURS, width)
    order = np.lexsort((ranks, -values.reshape(HOURS, CLIPS)[:, START:]), axis=1)
    for pct in [5, 10, 20]:
        n = math.ceil(width * pct / 100)
        selected = np.zeros((HOURS, CLIPS), bool)
        selected[np.arange(HOURS)[:, None], START + order[:, :n]] = True
        assert np.all(selected.sum(axis=1) == n)
        yield pct, selected.ravel()


def run(args):
    x = features(read(args.index), args.engine)
    print("Feature SHA-256", digest(x), flush=True)
    if args.save:
        args.save.mkdir(exist_ok=True)
        np.save(args.save / "reconstructed.npy", x)
    found = {}
    for name, width in MODELS.items():
        key = f"binary_{name}"
        model = args.models / f"{key}.npz"
        y = scores(model, x, width)
        found[key] = y
        print(key, "model", digest(model.read_bytes()), "scores", digest(y), flush=True)
        if args.save:
            np.save(args.save / f"{key}.npy", y)
        for pct, chosen in masks(y):
            print(key, pct, int(chosen.sum()), digest(chosen), flush=True)
    if args.compare:
        for key, y in found.items():
            ref = np.load(args.compare / f"CDH-{key}.npy", allow_pickle=False)
            assert ref.shape == y.shape and digest(ref) == FROZEN[key]
            diff = np.flatnonzero(y != ref)
            print(key, "differences", len(diff), "max", np.max(abs(y - ref)), diff[:12])
            for (p, a), (_, b) in zip(masks(y), masks(ref), strict=True):
                print(key, p, "changed selections", np.sum(a & ~b))
    if args.engine == "scipy":
        for key, y in found.items():
            if digest(y) != FROZEN[key]:
                raise ValueError(f"{key} does not match the frozen prediction digest")
        print("Both complete probability arrays match the frozen hashes.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("models", type=Path)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--save", type=Path)
    parser.add_argument(
        "--engine", choices=("scipy", "numpy", "direct"), default="scipy"
    )
    run(parser.parse_args())
