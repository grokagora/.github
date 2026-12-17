"""Fetch crop strips from the LOLA team's SLDEM2015 512 px/degree float tiles."""

import hashlib
import subprocess

import numpy as np

BASE = "https://imbrium.mit.edu/DATA/SLDEM2015/TILES/FLOAT_IMG/"
# Tile, north and west edges, [row start, end), [column start, end), image and label digests.
CROPS = {
    "S14": (
        "30S_00S_315_360",
        0,
        315,
        (1612, 2115, 14064, 16692),
        "5305f987c47e6a9c7bee09aeb723d6459861a91ed9eb892fa797fcca790c67e8",
        "fe7acd63d8965cfad3f78f9b04f8980b8be322d81efec149657a6cb7cff5261a",
    ),
    "S15": (
        "00N_30N_000_045",
        30,
        0,
        (1607, 2463, 1832, 4762),
        "a9159aaa1b111fbfdc4e051699c754542b890040397f2d4e64daabd4751deab2",
        "575e055a07344769d74546d3fdbc8c10c2704dd684eed17babc890429ee6412b",
    ),
    "S16": (
        "30S_00S_000_045",
        0,
        0,
        (4331, 4839, 7910, 10548),
        "9306f7922b317ff3a91326fe53edf7e95efb7dea1e159cfca3642237e3e3fd86",
        "e45ee8710b15cdcb2f9dad1c48b2bea2b377ea0a1cc2e6e24823d3e64b6998b6",
    ),
}
PPD = 512
WIDTH = 45 * PPD
ROW_BYTES = WIDTH * 4


def download(stem, label, top, bottom, left, right):
    curl = ["curl", "-fsSL", "--retry", "3", "--max-time", "90"]
    subprocess.run([*curl, "-o", str(label), BASE + stem + ".LBL"], check=True)
    strips = []
    for start in range(top, bottom, 96):
        end = min(start + 96, bottom)
        size = (end - start) * ROW_BYTES
        span = f"{start * ROW_BYTES}-{end * ROW_BYTES - 1}"
        block = subprocess.check_output(
            [*curl, "--max-filesize", str(size), "--range", span, BASE + stem + ".IMG"]
        )
        if len(block) != size:
            raise ValueError(f"Truncated {stem} rows {start}:{end}")
        raw = np.frombuffer(block, dtype="<f4").reshape(-1, WIDTH)
        strips.append(raw[:, left:right].copy())
    return np.vstack(strips)


def read(station, cache):
    tile, north, west, (top, bottom, left, right), digest, label_hash = CROPS[station]
    stem = "SLDEM2015_512_" + tile + "_FLOAT"
    path, label = cache / f"{station}.npy", cache / f"{station}.lbl"
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        grid = download(stem, label, top, bottom, left, right)
        if hashlib.sha256(grid.tobytes()).hexdigest() != digest:
            raise ValueError(f"Changed image {stem}")
        np.save(path, grid, allow_pickle=False)
    grid = np.load(path, allow_pickle=False)
    if grid.shape != (bottom - top, right - left) or grid.dtype != "<f4":
        raise ValueError(f"Invalid grid {station}")
    if hashlib.sha256(grid.tobytes()).hexdigest() != digest:
        raise ValueError(f"Changed image crop {station}")
    if hashlib.sha256(label.read_bytes()).hexdigest() != label_hash:
        raise ValueError(f"Changed label {stem}")
    return grid, north - top / PPD, west + left / PPD
