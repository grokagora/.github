"""Measure storage for both sunrise readers, separating test data and model bytes."""

import gzip
import json

import numpy as np

from dawn import (
    HERE,
    METHODS,
    PLAN,
    STATIONS,
    alarms,
    encode,
    pack,
    recordings,
    similarity,
)


def floating(data, rules):
    chunks = []
    for i, site in enumerate(STATIONS):
        rule = rules[site]["value"]
        values = data[:, i, METHODS.index(rule["feature"])]
        raw = encode(values, rule["transform"])
        mask = np.isfinite(raw)
        saved = np.where(mask, raw, 0).astype("<f4")
        chunks.append(saved.tobytes())
        chunks.append(np.packbits(mask).tobytes())
        restored = np.where(mask, saved.astype(float), np.nan)
        if not np.array_equal(
            alarms(similarity(raw, rule)), alarms(similarity(restored, rule))
        ):
            raise ValueError(f"Float32 changes the result at {site}")
    return b"".join(chunks)


def summary():
    rules = json.loads(PLAN.read_text())
    data = recordings(False)
    bits = pack(data, rules)
    if bits != (HERE / "dawn.bin").read_bytes():
        raise ValueError("Check packed predictions")
    for reader, record in [("bit", bits), ("value", floating(data, rules))]:
        model = {site: rules[site][reader] for site in STATIONS}
        parameters = json.dumps(model, separators=(",", ":")).encode()
        print(
            reader,
            "bytes including masks",
            len(record),
            "model",
            len(parameters),
            "total",
            len(record) + len(parameters),
        )
        print(
            "  gzip level 6",
            len(gzip.compress(record, compresslevel=6, mtime=0)),
            "model",
            len(gzip.compress(parameters, compresslevel=6, mtime=0)),
        )


if __name__ == "__main__":
    summary()
