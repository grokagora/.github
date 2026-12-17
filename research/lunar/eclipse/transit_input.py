"""Rebuild the five-minute vibration envelopes from the aligned Apollo clips."""

import argparse
import csv
import gzip
import io
import warnings

import numpy as np

from learn import HERE, STATIONS, extract, grid_path, moons


def summarize(blocks):
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", "All-NaN slice")
        medians = np.nanmedian(blocks.reshape(-1, 30), axis=1)
    return np.log(medians.astype(float), where=medians > 0, out=np.full(144, np.nan))


def build():
    buffer = io.StringIO()
    out = csv.writer(buffer, lineterminator="\n")
    out.writerow(["date", "site", "method", "blocks", *(f"x{i}" for i in range(144))])
    for part in ("train", "test"):
        for t, _ in moons(part):
            if t.date().isoformat() < "1971-08-06":
                continue
            for site in STATIONS:
                blocks = np.load(grid_path(t, site))
                count = np.isfinite(blocks[1080:3240, 0]).sum()
                for method in ("band", "energy"):
                    bins = summarize(extract(blocks, method))
                    out.writerow(
                        [
                            t.date(),
                            site,
                            method,
                            count,
                            *(repr(float(x)) if np.isfinite(x) else "" for x in bins),
                        ]
                    )
    return buffer.getvalue().encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    path = HERE / "transit-input.csv.gz"
    if parser.parse_args().check:
        if gzip.decompress(path.read_bytes()) != build():
            raise ValueError(f"{path.name} differs")
    else:
        path.write_bytes(gzip.compress(build(), mtime=0))
