"""Read and verify six-hour station windows and the shorter lunar-night timing trial."""

import csv
import io
import sys
from datetime import datetime
from pathlib import Path

import night
import numpy as np

HERE = Path(__file__).parent


def rows(name):
    with (HERE / name).open() as src:
        return list(csv.DictReader(src))


def save(name, labels, records):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(labels.split())
    for row in records:
        w.writerow([round(float(v), 8) if isinstance(v, (float, np.floating)) else v for v in row])
    path = HERE / name
    if "--check" in sys.argv:
        if path.read_text() != out.getvalue():
            raise ValueError(f"{name} changed")
    else:
        path.write_text(out.getvalue())


def day(utc):
    return (datetime.fromisoformat(utc.removesuffix("Z")) - night.START).total_seconds() / 86400


data = rows("midnights.csv")
utc = np.array([r["utc"] for r in data])
