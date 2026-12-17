"""Pack quality counts and spectral measurements for the browser replay."""

import argparse
import csv
import gzip
import struct
from pathlib import Path

HERE = Path(__file__).parent


def pack():
    data = bytearray()
    with gzip.open(HERE / "halfhours.csv.gz", "rt") as fp:
        for i, row in enumerate(csv.DictReader(fp)):
            if row["station"] != ("14", "15", "16")[i % 3]:
                raise ValueError(f"Bad station order at {row['utc']}")
            data.extend(
                struct.pack("<Bd", int(row["blocks"]), float(row["band"] or "nan"))
            )
    if len(data) != 1369 * 48 * 3 * 9:
        raise ValueError("Incomplete interval")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        if args.target.read_bytes() != pack():
            raise ValueError("Unexpected browser data")
    else:
        args.target.write_bytes(pack())
