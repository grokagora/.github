"""Cache the development records, then separately fetch locked search stages."""

import argparse
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CACHE = HERE / ".raw"
FAMILY = BASE / "families"
GRAVITY = FAMILY / "gravity"
sys.path.insert(0, str(GRAVITY))
import sources
from sources import acquire

TRAINING = {
    "A6": ("1976-211-1933", "1976-157-1051", "1976-184-1055"),
    "A7": ("1976-184-0314", "1976-073-1320", "1976-211-0435"),
    "A74": ("1976-184-2307", "1976-157-1135", "1976-211-2317"),
}
TAPES = {
    "1976-073-1320": ("1.30", "8a5df16927c0df834631fd74fd827cca"),
    "1976-157-1051": ("4.18", "78f7d9611b9cfae01c6d319294663604"),
    "1976-184-1055": ("5.15", "aad420d3e3b845ee3f9b78784fc30796"),
    "1976-211-1933": ("6.24", "876316a5739fc6e26493fbdcd23c27ae"),
    "1976-184-0314": ("5.14", "1021c3a99ec7906ec524a97b7c7c1583"),
    "1976-211-0435": ("6.23", "3ba45dba8ee896d1f289b84fef0bc5b5"),
    "1976-157-1135": ("4.18", "78f7d9611b9cfae01c6d319294663604"),
    "1976-184-2307": ("5.16", "88b09674353e9f9cf62434fe485e64b6"),
    "1976-211-2317": ("6.25", "34638f85cbb7d97c5f522c1e32b5ef1e"),
}
acquire.CACHE = CACHE


def training():
    sources.CACHE = CACHE
    yield acquire.fetch("followup", "1976-157")
    for tape, digest in dict.fromkeys(TAPES.values()):
        yield sources.wtn(tape, digest)


def verify(group, files, collect):
    CACHE.mkdir(exist_ok=True)
    spec = HERE / f"{group}.sha256"
    lines = []
    for path in files:
        print(path.name, path.stat().st_size, flush=True)
        lines.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n")
    if collect:
        spec.write_text("".join(lines))
    elif spec.read_text() != "".join(lines):
        raise ValueError(f"{group} archive differs from manifest")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    verify("training", training(), args.collect)
