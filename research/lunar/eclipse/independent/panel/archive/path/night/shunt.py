"""Compare the Apollo 15 midnight signal in two states of station shunt current."""

import argparse
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from receivers import HERE, by_receiver, frames, pooled, read, save


def scans(data):
    groups = list(by_receiver(data))
    kept = pooled(groups)
    kept = kept[kept[:, 2] <= 8]
    matches = []
    for receiver, group in groups:
        keys = group[np.isin(group[:, 0], kept[:, 0]), 0]
        rows = np.unique(data[data[:, 1] == int(receiver)], axis=0)
        first = np.searchsorted(rows[:, 0], keys)
        matches.append(rows[first[:, None] + np.arange(90)])
    b = np.vstack(matches)
    b = b[np.argsort(b[:, 0, 0])]
    if not np.array_equal(b[:, 38, 0], kept[:, 5]):
        raise ValueError("Check frame alignment")
    return kept[:, 1], b


def counter(path, stamp):
    # Word 15 of even ALSEP frames carries a seven-bit SIDE frame counter.
    f = np.frombuffer(path.read_bytes(), ">u4", offset=32).reshape(-1, 24)
    ok = (((f[:, 1] >> 21) & 7) == 2) & (f[:, 0] >> 31 == 0)
    ok &= (((f[:, 1] >> 17) & 1) == 1) & (f[:, 2] >> 8 == 0xE241D9)
    f = f[ok & (f[:, 2] & 2 == 0)].astype(np.int64)
    t = datetime.fromisoformat(stamp)
    center = round((t - datetime(t.year - 1, 12, 31)).total_seconds() * 1000)
    ms = (f[:, 0] << 4 | f[:, 1] >> 28) - center
    use = (ms >= -10800000) & (ms < 10800000)
    f, ms = f[use], ms[use]
    pairs = (np.diff(ms) >= 1180) & (np.diff(ms) <= 1240) & (np.diff(f[:, 1] >> 24 & 15) == 0)
    advanced = np.diff(f[:, 6] & 127) % 128 == 1
    return np.array([pairs.sum(), (pairs & advanced).sum()])


def peak(t, z):
    t = (t.ravel() - t[0, 0]) / 1000
    z = z.ravel()
    z = np.clip(z, np.median(z) - 22, np.median(z) + 22)
    z = z - z.mean()
    periods = np.arange(440, 510.5, 0.5)
    amp = np.abs(np.exp(2j * np.pi * t[None, :] / periods[:, None]) @ z)
    i = amp.argmax()
    return periods[i], round(2 * amp[i] / len(z), 6)


def states(rms, z, top, width):
    result = []
    for center in [top, top - 15]:
        v = rms[(abs(z - center) <= width).all(axis=1)]
        result.extend([len(v), round(np.median(v), 9) if len(v) >= 20 else ""])
    return result


def nights(root, cache):
    sources = defaultdict(list)
    for src in read(root / "thermal.csv") + read(root / "gain_tapes.csv"):
        folder = cache or (
            root.parents[3] / ".raw" if src["file"].startswith("p15s/") else root / ".raw"
        )
        sources[src["utc"]].append((folder, src))
    for row in read(root / "receivers.csv"):
        if row["station"] != "all":
            continue
        stamp = row["utc"]
        rms, b = scans(np.vstack([frames(*s) for s in sources[stamp]]))
        if len(rms) != int(row["clean_n"]) or round(np.median(rms), 9) != float(row["clean"]):
            raise ValueError(f"Check receiver selection at {stamp}")
        counts = np.zeros(2, dtype=int)
        for folder, src in sources[stamp]:
            if src["file"].startswith("wtns/"):
                counts += counter(folder / Path(src["file"]).name, stamp)
        plate = np.median(np.median(b[:, [3, 27, 42, 57, 70], 3], axis=1))
        z = b[:, [7, 43], 3]
        top = round(np.percentile(z, 95))
        yield [
            stamp,
            float(row["feb_cos"]),
            len(b),
            float(row["clean"]),
            plate,
            *counts,
            *peak(b[:, [7, 43], 0], z),
            top,
            *states(rms, z, top, 4),
            *states(rms, z, top, 2),
        ]


def fits(rows):
    x = np.array([r[1] for r in rows])
    y = np.log([r[3] for r in rows])
    p = np.array([r[4] for r in rows])
    w = np.column_stack([np.ones(len(p)), p])
    xy = np.column_stack([x, y])
    residual = xy - w @ np.linalg.lstsq(w, xy, rcond=None)[0]
    yield ["all", "raw", *fit(x, y)]
    adjusted = fit(*residual.T)
    adjusted[1] = ""
    yield ["all", "plate_adjusted", *adjusted]
    early = np.array([r[0] < "1975" for r in rows])
    for k in [11, 15]:
        use = np.array([r[k] != "" and r[k + 2] != "" for r in rows])
        for name, mask in [
            ("both", use),
            ("through_1974", use & early),
            ("later", use & ~early),
        ]:
            a, b = np.log([[r[k], r[k + 2]] for r, keep in zip(rows, mask) if keep]).T
            for key, values in [
                ("all", y[mask]),
                ("high", a),
                ("low", b),
                ("ratio", a - b),
            ]:
                yield [name + ("_tight" if k == 15 else ""), key, *fit(x[mask], values)]


def fit(x, y):
    return [
        len(x),
        round(np.exp(np.median(y)), 7),
        round(np.corrcoef(x, y)[0, 1], 6),
        round(100 * np.expm1(2 * np.polyfit(x, y, 1)[0]), 4),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = list(nights(args.root.resolve(), args.cache))
    fields = [
        "utc",
        "feb_cos",
        "scans",
        "rms",
        "plate",
        "side_pairs",
        "side_steps",
        "peak_s",
        "amplitude",
        "top",
        "high_n",
        "high",
        "low_n",
        "low",
        "tight_high_n",
        "tight_high",
        "tight_low_n",
        "tight_low",
    ]
    save("shunt.csv", fields, rows, args.check)
    save(
        "shunt_fit.csv",
        ["subset", "measure", "n", "median", "r", "contrast_pct"],
        fits(rows),
        args.check,
    )


if __name__ == "__main__":
    main()
