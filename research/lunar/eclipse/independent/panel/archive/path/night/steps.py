"""Check whether isolated jumps or digitizer offset explain the annual SHZ statistic."""

import argparse
import csv
import hashlib
import io
from datetime import datetime
from pathlib import Path

import numpy as np
from obspy import read

HERE = Path(__file__).resolve().parent


def measures(data):
    b = data[: len(data) // 530 * 530].reshape(-1, 530)
    valid = b != -1
    adjacent = valid[:, 1:] & valid[:, :-1]
    d = np.where(adjacent, np.abs(np.diff(b.astype(float), axis=1)), 0)
    n = adjacent.sum(axis=1)
    keep = (n >= 390) & (d.max(axis=1) > 0)
    d, n = d[keep], n[keep]
    a, v = b[keep], valid[keep]
    mean = np.sum(a, axis=1, where=v) / v.sum(axis=1)
    rms = np.sqrt((d**2).sum(axis=1) / n)
    capped = np.sqrt((np.minimum(d, 2) ** 2).sum(axis=1) / n)
    return np.column_stack(
        (rms, capped, (d > 0).sum(axis=1) / n, (d == 1).sum(axis=1) / n, mean, np.abs(mean - np.rint(mean)))
    )


def nights(root):
    with (root / "midnights.csv").open() as fp:
        for row in csv.DictReader(fp):
            if int(row["blocks"]) < 1080:
                continue
            utc = row["utc"]
            t = datetime.fromisoformat(utc)
            path = root / ".raw" / f"{t:%Y-%j}.mseed"
            if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"{utc} digest")
            stream = read(str(path), format="MSEED")
            blocks = np.concatenate([measures(tr.data) for tr in stream])
            medians = np.median(blocks, axis=0)
            if len(blocks) != int(row["blocks"]) or round(float(medians[0]), 9) != float(row["median_rms"]):
                raise ValueError(f"{utc} block selection")
            phase = np.cos(2 * np.pi * (t - datetime(1972, 2, 1)).total_seconds() / (86400 * 365.2422))
            yield utc, phase, *medians


def report(rows):
    for start, end in [("1971", "1972-04-22"), ("1972-04-22", "1975"), ("1975", "1978")]:
        data = np.array([r[1:] for r in rows if start <= r[0] < end]).T
        x = data[0]
        y = np.log(data[1])
        results = [np.corrcoef(x, np.log(v))[0, 1] for v in data[1:5]]
        for v in data[5:]:
            matrix = np.column_stack((np.ones(len(x)), v))
            pair = np.column_stack((x, y))
            residuals = pair - matrix @ np.linalg.lstsq(matrix, pair, rcond=None)[0]
            results.append(np.corrcoef(residuals.T)[0, 1])
        print(start, len(x), *[f"{value:.4f}" for value in results])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = list(nights(args.root))
    text = io.StringIO()
    out = csv.writer(text, lineterminator="\n")
    out.writerow(
        [
            "utc",
            "feb_cos",
            "rms",
            "rms_cap2",
            "changed",
            "one_count",
            "mean_code",
            "nearest_integer_distance",
        ]
    )
    for utc, *values in rows:
        out.writerow([utc, *[f"{v:.9f}" for v in values]])
    file = HERE / "steps.csv"
    if args.check:
        if file.read_bytes() != text.getvalue().encode():
            raise ValueError("steps.csv differs")
    else:
        file.write_bytes(text.getvalue().encode())
    print("start n rms cap2 changed one_count partial_mean partial_distance")
    report(rows)


if __name__ == "__main__":
    main()
