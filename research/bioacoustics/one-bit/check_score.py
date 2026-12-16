"""Audit packed C scores against literal bit-by-bit comparisons, no packages required."""

import argparse
import random
import struct
import subprocess
from collections import Counter
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory

WEIGHTS = (-1, 2, 2, -1, -2, -1, 1, 1, 0, -1)


@cache
def reference(bits):
    assert len(bits) == 500
    windows = []
    for start in range(11, 392, 10):
        value = 0
        for d, weight in enumerate(WEIGHTS, start=1):
            value += weight * sum(
                bits[j] != bits[j + d] for j in range(start, start + 90)
            )
        windows.append(value)
    assert len(windows) == 39
    return max(windows) * 100000 + sum(windows)


def encode(clips):
    stream = "".join(clips)
    stream += "0" * (-len(stream) % 8)
    return bytes(int(stream[i : i + 8], 2) for i in range(0, len(stream), 8))


def examples():
    yield "0" * 500
    yield "1" * 500
    for period in range(2, 22):
        for size in {1, period // 2, period - 1}:
            for offset in range(3):
                yield "".join(
                    "1" if (k + offset) % period < size else "0" for k in range(500)
                )
    for pos in (0, 10, 11, 12, 20, 21, 100, 101, 390, 391, 480, 481, 490, 491, 499):
        bit = "0" * pos + "1" + "0" * (499 - pos)
        yield bit
        yield bit.translate(str.maketrans("01", "10"))
    for offset in (0, 10, 11, 90, 254, 390, 391, 410):
        yield "0" * offset + "11000" * 18 + "0" * (410 - offset)
    rng = random.Random(20261216)
    for k in (3, 10, 25, 100, 250, 499):
        for _ in range(12):
            positions = set(rng.sample(range(500), k))
            yield "".join("1" if i in positions else "0" for i in range(500))


def run(exe):
    clips = list(examples())
    signs = Counter((reference(x) > 0) - (reference(x) < 0) for x in clips)
    assert min(signs[k] for k in (-1, 0, 1)) > 0
    assert reference("0" * 500) == reference("1" * 500) == 0
    tests = [[], clips[:1], clips[-1:], clips, clips[::-1], clips + clips[:1]]
    # Cross the 4096-pair I/O boundary on both byte and half-byte alignments.
    tests.extend((clips * (n // len(clips) + 1))[:n] for n in (8191, 8192, 8193, 8194))
    with TemporaryDirectory() as directory:
        path = Path(directory) / "samples.bits"
        for seq in tests:
            path.write_bytes(encode(seq))
            payload = subprocess.check_output([exe, path])
            actual = [v for (v,) in struct.iter_unpack("<q", payload)]
            assert len(actual) == len(seq)
            for i, (clip, value) in enumerate(zip(seq, actual)):
                assert value == reference(clip), (i, value, reference(clip))
        for bad in (
            bytes(1),
            bytes(62),
            bytes(64),
            bytes(124),
            bytes(62) + b"\x01",
            bytes(126),
        ):
            path.write_bytes(bad)
            result = subprocess.run([exe, path], check=False, capture_output=True)
            assert result.returncode == 1 and b"Invalid clip" in result.stderr
    print(
        f"{len(clips)} test vectors, {len(set(clips))} unique. Negative {signs[-1]}, zero {signs[0]}, positive {signs[1]}."
    )
    print(f"Matched {sum(map(len, tests))} scores, rejected 6 invalid streams.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    run(parser.parse_args().executable.resolve())
