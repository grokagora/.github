"""Trace model output changes to tied peak windows without reading any labels."""

import argparse
import zlib
from pathlib import Path

import numpy as np


def compare(filename, canonical, alternate):
    packed = zlib.decompress(filename.read_bytes())
    bits = np.unpackbits(np.frombuffer(packed, dtype=np.uint8)).reshape(-1, 500)
    first = np.load(canonical / "reconstructed.npy", mmap_mode="r")
    second = np.load(alternate / "reconstructed.npy", mmap_mode="r")
    assert first.shape == second.shape == (744 * 720, 62)
    changed = np.flatnonzero(
        np.any(np.abs(first[:, :50] - second[:, :50]) > 1e-5, axis=1)
    )
    print("Clips with an individual feature change above 1e-5", len(changed))
    if not len(changed):
        return
    frames = bits[changed][
        :, np.arange(100) + np.arange(0, 401, 20)[:, None]
    ] * np.hanning(100)
    power = np.abs(np.fft.rfft(frames, axis=2)[:, :, 15:28]) ** 2
    energy = np.sort(power.sum(axis=2), axis=1)
    gap = (energy[:, -1] - energy[:, -2]) / energy[:, -1]
    assert np.all(gap < 1e-12)
    print("Largest relative gap between two strongest windows", gap.max())
    for model, radius in (("clip", 0), ("context", 3)):
        name = f"binary_{model}.npy"
        a = np.load(canonical / name)
        b = np.load(alternate / name)
        mismatches = np.flatnonzero(a != b)
        near = np.zeros(len(a), bool)
        for offset in range(-radius, radius + 1):
            keep = changed[(changed + offset) // 720 == changed // 720]
            near[keep + offset] = True
        assert np.all(near[mismatches])
        print(
            model, len(mismatches), "probabilities changed, all in range of a tied peak"
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("alternative", type=Path)
    args = parser.parse_args()
    compare(args.index, args.reference, args.alternative)
