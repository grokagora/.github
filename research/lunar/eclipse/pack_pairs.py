"""Pack the independently ordered energy records and a separate answer key."""

import argparse
import csv
import gzip
import json
import math
import struct
from pathlib import Path

HERE = Path(__file__).parent


def files():
    data = {"14": [], "16": []}
    for group, name in enumerate(("transit-input", "extra-clips", "phase-clips")):
        with gzip.open(HERE / f"{name}.csv.gz", "rt") as fp:
            rows = csv.reader(fp)
            next(rows)
            for tag, site, method, count, *fields in rows:
                if tag < "1972-04-22" or site not in data or method != "energy":
                    continue
                bins = struct.pack(
                    "<144d", *(float(s) if s else math.nan for s in fields)
                )
                data[site].append((bins, tag, int(count), group))
    raw = bytearray()
    labels = {}
    for site, clips in data.items():
        labels[site] = []
        for bins, tag, count, group in sorted(clips, key=lambda row: row[0]):
            labels[site].append(tag)
            raw.extend(struct.pack("<BH", group, count))
            raw.extend(bins)
    with (HERE / "geometry/contacts.csv").open() as fp:
        dark = {
            (r["date"], r["station"])
            for r in csv.DictReader(fp)
            if r["full_in_utc"] and int(r["deployed"])
        }
    labels["targets"] = sorted(d for d, s in dark if s == "S14" and (d, "S16") in dark)
    return {
        "clips.bin": raw,
        "answers.json": (json.dumps(labels, separators=(",", ":")) + "\n").encode(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, payload in files().items():
        target = args.directory / name
        if args.check:
            if target.read_bytes() != payload:
                raise ValueError(f"{name} differs")
        else:
            target.write_bytes(payload)
