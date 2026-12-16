"""Time separate scorer processes. Validate each result outside the timed interval."""

import argparse
import csv
import hashlib
import random
import statistics
import struct
import subprocess
import zlib
from pathlib import Path
from time import perf_counter_ns

from check_score import reference


def trial(exe, src, dest):
    start = perf_counter_ns()
    with dest.open("wb") as stream:
        subprocess.run([exe, src], check=True, stdout=stream)
    return perf_counter_ns() - start


def spot_check(src, scores):
    payload = src.read_bytes()
    n = len(scores) // 8
    assert len(payload) == (500 * n + 7) // 8
    ids = {0, 1, n - 2, n - 1, 8191, 8192}
    ids.update(random.Random(20261216).sample(range(n), 100))
    for i in sorted(ids):
        off, skip = divmod(500 * i, 8)
        bits = "".join(f"{x:08b}" for x in payload[off : off + 63])
        value = reference(bits[skip : skip + 500])
        assert struct.unpack_from("<q", scores, i * 8)[0] == value, i
    print(
        len(ids),
        "scalar checks passed. Input SHA-256",
        hashlib.sha256(payload).hexdigest(),
    )


def measure(exe, archive, channel, output, runs):
    with (Path(__file__).with_name("timing.csv")).open() as f:
        ref = next(r for r in csv.DictReader(f) if r["stream"] == channel)
    src = output.with_suffix(".bin")
    decoder = zlib.decompressobj()
    with archive.open("rb") as f:
        decoded = decoder.decompress(f.read(33480001), 33480001)
        assert decoder.eof and not decoder.unused_data and not f.read(1)
    assert hashlib.sha256(decoded).hexdigest() == ref["raw_payload_sha256"]
    src.write_bytes(decoded)

    dest = output.with_suffix(".i64le")
    elapsed = [trial(exe, src, dest)]
    expected = dest.read_bytes()
    assert hashlib.sha256(expected).hexdigest() == ref["raw_scores_sha256"]
    for _ in range(runs):
        elapsed.append(trial(exe, src, dest))
        assert dest.read_bytes() == expected
    with output.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["index", "clips", "bytes_in", "bytes_out", "elapsed_ns"])
        for i, dt in enumerate(elapsed):
            writer.writerow(
                [i, len(expected) // 8, src.stat().st_size, len(expected), dt]
            )
    print(
        "Scores matched",
        len(expected) // 8,
        "SHA-256",
        hashlib.sha256(expected).hexdigest(),
    )
    print(
        "First ns",
        elapsed[0],
        "repeats",
        runs,
        "min/median/max ns",
        min(elapsed[1:]),
        statistics.median(elapsed[1:]),
        max(elapsed[1:]),
        flush=True,
    )
    spot_check(src, expected)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("payload", type=Path)
    parser.add_argument("--channel", choices=("CDH", "CHZ"), default="CDH")
    parser.add_argument("output", type=Path)
    parser.add_argument("--runs", type=int, default=31)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("Choose at least one repeat.")
    if any(
        args.output.with_suffix(suffix).exists()
        for suffix in (".bin", ".csv", ".i64le")
    ):
        parser.error("Choose an unused output prefix.")
    measure(
        args.executable.resolve(), args.payload, args.channel, args.output, args.runs
    )
