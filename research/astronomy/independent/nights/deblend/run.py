"""Replay the motion and difference-flux tests from the cached CCDs."""

import argparse
import csv
import io
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from frames import load
from motion import velocity_test
from contrast import contrast_test
from blend import positions, shape_test
from fetch import BANDS


def output(name, rows, check):
    path = HERE / f"{name}.csv"
    data = list(rows)
    stream = io.StringIO()
    table = csv.DictWriter(stream, fieldnames=data[0], lineterminator="\n")
    table.writeheader()
    for row in data:
        table.writerow({k: f"{v:.6f}" if isinstance(v, float) else v for k, v in row.items()})
    if check:
        if path.read_text() != stream.getvalue():
            raise ValueError(f"{path.name} changed")
    else:
        path.write_text(stream.getvalue())
    print(path.name, len(data), flush=True)


def calibration(sets):
    for date, (_, group) in zip(BANDS, sets, strict=True):
        for f in group:
            yield dict(date=date, image=f.name, band=f.band, science=int(f.source),
                       stars=len(f.stars), median_offset=f.scatter, flux_scale=f.throughput,
                       noise=f.noise, valid=int(np.isfinite(f.pixels[:, 0, 0]).sum()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--plot", action="store_true")
    args = parser.parse_args()
    sets = [load(date) for date in BANDS]
    output("calibration", calibration(sets), args.check)
    output("motion", velocity_test(sets[:2]), args.check)
    late = [data for _, data in sets[2:]]
    output("contrast", contrast_test(late), args.check)
    output("october", positions(late[1]), args.check)
    output("shapes", shape_test(late[1]), args.check)
    if args.plot:
        from plot import fields
        fields(late)


if __name__ == "__main__":
    main()
