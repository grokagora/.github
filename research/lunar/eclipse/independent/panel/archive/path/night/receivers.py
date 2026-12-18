"""Decode short-period fluctuations independently for each Earth tracking station."""

import argparse
import csv
import hashlib
import io
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
# One tuple per packed PSE word. WTN stores all 64 ALSEP words in order.
PSE = (
    (1, 2, 3),
    (4, 6, 8),
    (9, 10, 11),
    (12, 13, 14),
    (16, 18, 20),
    (22, 24, 25),
    (26, 27, 28),
    (29, 30, 32),
    (33, 34, 35),
    (36, 37, 38),
    (40, 41, 42),
    (43, 44, 45),
    (46, 48, 50),
    (52, 54, 57),
    (58, 59, 60),
    (61, 62, 64),
)
VALID = np.array([i for i in range(4, 65, 2) if i not in (24, 46, 56)])
RX = tuple(f"{k:02d}" for k in range(16))


def read(path):
    with path.open() as fp:
        return list(csv.DictReader(fp))


def frames(root, src, radius_ms=10800000):
    path = root / Path(src["file"]).name
    data = path.read_bytes()
    if hashlib.md5(data).hexdigest() != src["md5"]:
        raise ValueError(f"{path.name} differs from index")
    date = datetime.fromisoformat(src["utc"])
    center = round((date - datetime(date.year - 1, 12, 31)).total_seconds() * 1000)
    if path.name.startswith("pse."):
        records = np.frombuffer(data, ">u2").reshape(-1, 9728)
        if not (records[:, [0, 1, 4, 5]] == (1, 15, date.year, 0)).all():
            raise ValueError(path.name)
        flags = ((records[:, 7, None] >> np.arange(3)) & 1).flatten()
        f = records[:, 8:].copy().view(">u4").reshape(-1, 18)
        ok = (np.repeat(flags, 90) == 0) & (((f[:, 1] >> 18) & 63) == 0)
        words = [v for packed in PSE for v in packed]
        positions = np.array([words.index(v) for v in (33, 37, *VALID)])
    else:
        if data[:16] != data[16:32] or hashlib.sha256(data).hexdigest() != src["sha256"]:
            raise ValueError(path.name)
        f = np.frombuffer(data, ">u4", offset=32).reshape(-1, 24)
        ok = ((f[:, 1] >> 21) & 7) == 2
        positions = np.array([33, 37, *VALID]) - 1
    ms = ((f[:, 0].astype(np.int64) << 4) | (f[:, 1] >> 28)) - center
    ok &= f[:, 0] >> 31 == 0
    ok &= (ms >= -radius_ms) & (ms < radius_ms)
    ok &= ((f[:, 1] >> 17) & 1) == 1
    ok &= f[:, 2] >> 8 == 0xE241D9
    f = f[ok].astype(np.int64)
    values = (f[:, 2 + positions // 3] >> (22 - 11 * (positions % 3))) & 1023
    return np.column_stack((ms[ok], (f[:, 1] >> 24) & 15, f[:, 2] & 255, values))


def blocks(rows):
    # Use one complete transmission cycle, beginning at frame one and ending with frame zero.
    rows = np.unique(rows, axis=0)
    t = rows[:, 0]
    bits = rows[:, 2]
    first = np.flatnonzero((bits >> 1) == 1)
    first = first[first + 90 <= len(t)]
    seq = first[:, None] + np.arange(90)
    valid = (bits[seq] >> 1 == np.arange(1, 91) % 90).all(axis=1)
    valid &= ((bits[seq[:, :5]] & 1) == [1, 0, 0, 1, 1]).all(axis=1)
    dt = np.diff(t[seq], axis=1)
    valid &= ((dt >= 590) & (dt <= 620)).all(axis=1)
    seq = seq[valid]
    d = np.diff(rows[seq, 5:], axis=2)[:, :, np.diff(VALID) == 2]
    rms = np.sqrt((d * d).mean(axis=(1, 2)))
    peak = np.max(abs(d), axis=(1, 2))
    keep = peak > 0
    # AL-6 is word 33 in frame 39. DL-07 is word 37 in the odd frames.
    mode_at = seq[keep, 38]
    temperature = np.median(rows[seq[keep, ::2], 4], axis=1)
    return np.column_stack(
        (t[seq[keep, 0]], rms[keep], peak[keep], rows[mode_at, 3], temperature, t[mode_at])
    )


def scores(tag, rows, key):
    x = np.array([r[2] for r in rows])
    y = np.log([r[key] for r in rows])
    station = np.array([r[1] for r in rows])
    groups = station[:, None] == np.unique(station)
    z = np.column_stack((x, y))
    residual = z - groups @ np.linalg.lstsq(groups, z, rcond=None)[0]
    result = [tag, len(rows), len({r[0] for r in rows})]
    for a, b in (z.T, residual.T):
        slope = np.polyfit(a, b, 1)[0]
        result.extend([round(np.corrcoef(a, b)[0, 1], 6), round(100 * np.expm1(2 * slope), 4)])
    return result


def report(rows):
    pooled = [r for r in rows if r[1] == "all"]
    if len(pooled) != 76 or min(r[6] for r in pooled) < 120:
        raise ValueError("Check combined coverage")
    yield scores("pooled", pooled, 5)
    yield scores("clean", pooled, 7)
    for year in range(1971, 1978):
        yield scores(f"year_{year}", [r for r in pooled if r[0].startswith(str(year))], 7)
    for n in (30, 60, 120):
        sites = [r for r in rows if r[1] != "all" and r[6] >= n]
        yield scores(f"id_nights_{n}", sites, 7)
        best = {}
        for r in sites:
            if r[0] not in best or best[r[0]][6] < r[6]:
                best[r[0]] = r
        yield scores(f"dominant_{n}", list(best.values()), 7)
        for station in RX:
            one = [r for r in sites if r[1] == station]
            if len(one) >= 3:
                yield scores(f"id_{station}_{n}", one, 7)


def stats(stamp, xa, station, values):
    t = (datetime.fromisoformat(stamp) - datetime(1972, 2, 1)).total_seconds() / 86400
    x = np.cos(2 * np.pi * t / 365.2422)
    clean = values[values[:, 2] <= 8]
    return [
        stamp,
        station,
        round(x, 9),
        xa,
        len(values),
        round(np.median(values[:, 1]), 9),
        len(clean),
        round(np.median(clean[:, 1]), 9) if len(clean) else "",
    ]


def save(name, header, rows, check):
    output = io.StringIO()
    out = csv.writer(output, lineterminator="\n")
    out.writerow(header)
    out.writerows(rows)
    file = HERE / name
    if check:
        if file.read_bytes() != output.getvalue().encode():
            raise ValueError(f"{name} differs")
    else:
        file.write_text(output.getvalue())


def nights(root, cache):
    sources = defaultdict(list)
    for src in read(root / "thermal.csv") + read(root / "gain_tapes.csv"):
        folder = cache or (
            root.parents[3] / ".raw" if src["file"].startswith("p15s/") else root / ".raw"
        )
        sources[src["utc"]].append((folder, src))
    for r in read(root / "midnights.csv"):
        stamp, xa = r["utc"], float(r["median_rms"])
        frames_night = np.vstack([frames(*src) for src in sources[stamp]])
        yield stamp, xa, list(by_receiver(frames_night))


def by_receiver(rows):
    for receiver in np.unique(rows[:, 1]):
        group = blocks(rows[rows[:, 1] == receiver])
        if len(group):
            yield RX[receiver], group


def pooled(groups):
    b = np.vstack([v for _, v in groups])
    b = b[np.argsort(b[:, 0])]
    singles = (np.diff(b[:, 0], prepend=-1e10) > 1000) & (np.diff(b[:, 0], append=1e10) > 1000)
    return b[singles]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    rows = []
    for stamp, xa, groups in nights(root, args.cache):
        for receiver, b in groups:
            rows.append(stats(stamp, xa, receiver, b))
        rows.append(stats(stamp, xa, "all", pooled(groups)))
    save(
        "receivers.csv",
        ["utc", "station", "feb_cos", "xa", "blocks", "rms", "clean_n", "clean"],
        rows,
        args.check,
    )
    save(
        "receiver_scores.csv",
        ["test", "pairs", "dates", "r", "contrast_pct", "within_id_r", "within_id_pct"],
        report(rows),
        args.check,
    )


if __name__ == "__main__":
    main()
