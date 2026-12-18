"""Match Apollo 15 records by digital baseline on disjoint sample blocks."""

import argparse
import csv
import hashlib
import io
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from obspy import read

HERE = Path(__file__).resolve().parent
OFFSETS = (0, -2, -1, 1, 2)
EPOCH = datetime(1972, 2, 1)


def blocks(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{path.name} digest")
    if not path.stat().st_size:
        return None
    traces = read(str(path), format="MSEED")
    if any(
        (t.stats.station, t.stats.channel, t.stats.sampling_rate) != ("S15", "SHZ", 53) for t in traces
    ):
        raise ValueError(f"Unexpected data in {path.name}")
    y = np.concatenate([t.data[: len(t) // 530 * 530].reshape(-1, 530) for t in traces])
    ok = y != -1
    adjacent = ok[:, :-1] & ok[:, 1:]
    steps = np.where(adjacent, abs(np.diff(y.astype(float), axis=1)), 0)
    n = adjacent.sum(1)
    peak = steps.max(1)
    regular = (
        (ok[:, 32:] == ok[:, :-32]).all(1) & (ok[:, :32].sum(1) == 28) & (adjacent[:, :32].sum(1) == 24)
    )
    keep = (n >= 390) & (peak > 0) & (peak <= 8) & regular
    if keep.sum() < 1080:
        return None
    mean = np.sum(y[keep], axis=1, where=ok[keep]) / ok[keep].sum(1)
    rms = np.sqrt((steps[keep] ** 2).sum(1) / n[keep])
    return np.column_stack((mean, rms))


def series(root):
    by_offset = {k: {} for k in OFFSETS}
    with (root / "sampling.csv").open() as fp:
        for record in csv.DictReader(fp):
            date = record["utc"]
            offset = int(record["offset_d"])
            center = datetime.fromisoformat(date) + timedelta(days=offset)
            values = blocks(root / ".raw" / f"{center:%Y-%j}.mseed", record["sha256"])
            if values is None:
                continue
            x = np.cos((center - EPOCH).total_seconds() * 2 * np.pi / (86400 * 365.2422))
            med = np.concatenate(
                [np.median(part, axis=0) for part in (values, values[::2], values[1::2])]
            )
            by_offset[offset][date] = (len(values), x, *med)
    return by_offset


def match(pool, baseline, width):
    high = [d for d, r in pool.items() if r[1] >= 0.5]
    low = [d for d, r in pool.items() if r[1] <= -0.5]
    edges = sorted((abs(pool[i][baseline] - pool[j][baseline]), i, j) for i in high for j in low)
    used = set()
    for gap, i, j in edges:
        if gap > width:
            break
        if i not in used and j not in used:
            used.update((i, j))
            yield i, j


def comparisons(sets):
    for stage in ("local", "fixed"):
        for split, baseline, score in (("odd", 4, 7), ("even", 6, 5)):
            for width in (0.05, 0.10, 0.15, 0.20, 0.50):
                for offset, pool in sets.items():
                    if stage == "fixed" and not offset:
                        continue
                    chosen = sets[0] if stage == "fixed" else pool
                    for i, j in match(chosen, baseline, width):
                        if i not in pool or j not in pool:
                            continue
                        k = 3 if stage == "fixed" else score
                        a, b = pool[i][k], pool[j][k]
                        yield [
                            stage,
                            split,
                            width,
                            offset,
                            i,
                            j,
                            chosen[i][baseline],
                            chosen[j][baseline],
                            a,
                            b,
                            100 * (a / b - 1),
                        ]


def contrast(pool):
    x, z, y = np.array([[r[1], r[4], r[7]] for r in pool.values()]).T
    for width in (0, 0.1, 0.2, 0.3, 0.5, 1.0):
        bins = np.floor(z / width) if width else np.zeros(len(x))
        xy = np.column_stack((x, np.log(y)))
        used = 0
        for b in np.unique(bins):
            keep = bins == b
            used += int(keep.sum() > 1) * int(keep.sum())
            xy[keep] -= xy[keep].mean(axis=0)
        a, b = xy.T
        yield [width, len(x), used, len(np.unique(bins)), 100 * np.expm1(2 * (a @ b) / (a @ a))]


def save(name, header, rows, check):
    path = HERE / name
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header.split())
    for r in rows:
        writer.writerow([round(v, 9) if isinstance(v, float) else v for v in r])
    if check:
        if path.read_text() != out.getvalue():
            raise ValueError(f"Replay differs from {path.name}")
    else:
        path.write_text(out.getvalue())


def main(root, check):
    sets = series(root)
    rows = ([d, o, *r] for o, p in sets.items() for d, r in p.items())
    save(
        "offset_days.csv",
        "midnight offset_d n feb mean rms odd_mean odd_rms even_mean even_rms",
        rows,
        check,
    )
    fits = ([o, *r] for o, p in sets.items() for r in contrast(p))
    save("offset_fits.csv", "offset_d width dates matched_dates bins feb_pct", fits, check)
    save(
        "offset_pairs.csv",
        "stage baseline width offset_d high low code_high code_low rms_high rms_low pct",
        comparisons(sets),
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    main(args.root, args.check)
