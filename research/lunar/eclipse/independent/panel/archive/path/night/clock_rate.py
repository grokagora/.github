"""Measure Apollo 15 frame spacing within a receiver and compare the two processors."""

import argparse
import hashlib
import subprocess
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from receivers import frames, read, save
from shunt import scans

HERE = Path(__file__).resolve().parent
MS = 32000 / 53
SWITCHES = {
    "pse.a15.1.131": "1971-12-08T22:45:00",
    "pse.a15.1.141": "1971-12-18T23:13:00",
    "wtn.6.22": "1976-07-28T15:24:00",
    "wtn.9.9": "1976-10-19T14:24:00",
}


def duration(b, lo, hi):
    # A robust frame-one estimate uses all 90 millisecond timestamps.
    start = np.median(b[:, :, 0] - MS * np.arange(90), axis=1)
    elapsed = start[:, None] - start
    cycles = np.rint(elapsed / (90 * MS))
    receiver = b[:, 0, 1]
    use = (cycles >= lo) & (cycles <= hi) & (receiver[:, None] == receiver)
    ppm = 1e6 * (elapsed[use] / (cycles[use] * 90 * MS) - 1)
    valid = ppm[abs(ppm) < 150]
    if not len(valid):
        raise ValueError("No consistent same-receiver scan pairs")
    return [len(valid), round(np.median(valid), 6)]


def nights(root, cache):
    sources = defaultdict(list)
    for row in read(root / "thermal.csv") + read(root / "gain_tapes.csv"):
        path = cache or (root.parents[3] / ".raw" if row["file"].startswith("p15s/") else root / ".raw")
        sources[row["utc"]].append((path, row))
    for row in read(root / "receivers.csv"):
        if row["station"] != "all":
            continue
        stamp = row["utc"]
        rms, b = scans(np.vstack([frames(*p) for p in sources[stamp]]))
        if len(rms) != int(row["clean_n"]) or round(np.median(rms), 9) != float(row["clean"]):
            raise ValueError(f"Check scan alignment at {stamp}")
        ab, base, internal = np.median(b[:, [24, 45, 46], 3], axis=0)
        yield [
            stamp,
            "X" if ab >= 64 else "Y",
            ab,
            base,
            internal,
            len(b),
            *duration(b, 10, 40),
            *duration(b, 2, 6),
            float(row["clean"]),
            float(row["xa"]),
        ]


def residual(y, design):
    return y - design @ np.linalg.lstsq(design, y, rcond=None)[0]


def corr(a, b):
    return round(np.corrcoef(a, b)[0, 1], 6)


def compare(rows):
    t = np.array(
        [
            (datetime.fromisoformat(r[0]) - datetime(1972, 2, 1)).total_seconds() / (86400 * 365.2422)
            for r in rows
        ]
    )
    state = np.array([int(r[1] == "X") for r in rows])
    base, temp, slow, fast, rms, xa = np.array(rows)[:, [3, 4, 7, 9, 10, 11]].astype(float).T
    season = np.column_stack([np.ones(len(t)), np.cos(2 * np.pi * t), np.sin(2 * np.pi * t)])
    log_rms = np.log(rms)
    data = np.column_stack([slow, base, temp, log_rms, np.log(xa)])
    train = np.array([r[0] < "1975" for r in rows])
    fits = []
    points = []
    for tag, use in [("all", np.ones(len(t), bool)), ("early", train), ("later", ~train)]:
        design = np.column_stack([season, state, t])[use]
        z = residual(data[use], design)
        if tag == "all":
            points = [[r[0], r[1], *np.round(v, 7)] for r, v in zip(rows, z)]
        fits.append([tag, len(z), *[corr(z[:, 0], y) for y in z.T[1:]]])
    same = np.diff(state) == 0
    d = np.diff(data, axis=0)[same]
    fits.append(["successive", len(d), *[corr(d[:, 0], y) for y in d.T[1:]]])
    for name in ["X", "Y"]:
        use = np.array([r[1] == name for r in rows])
        z = residual(data[use], np.column_stack([season, t])[use])
        fits.append([name, len(z), *[corr(z[:, 0], y) for y in z.T[1:]]])
    age = []
    for label, mask in [
        ("X", state == 1),
        ("Y", state == 0),
        ("Y_since_1976", (state == 0) & ~train),
    ]:
        for sensor, values in [("at29", base), ("at30", temp)]:
            for degree in (1, 2):
                predictors = [values**i for i in range(1, degree + 1)]
                design = np.column_stack([season, t, *predictors])[mask]
                beta = np.linalg.lstsq(design, slow[mask], rcond=None)[0]
                age.append([label, len(design), sensor, degree, round(beta[3], 5)])
    adjust = []
    for name, controls in [
        ("raw", []),
        ("processor", [state]),
        ("interval", [state, slow]),
        ("short_pairs", [state, fast]),
        ("trend", [state, slow, t]),
        ("internal", [state, slow, t, temp]),
    ]:
        z = residual(
            np.column_stack([season[:, 1], log_rms, np.log(xa)]),
            np.column_stack([season[:, 0], *controls]),
        )
        slopes = (z[:, 0] @ z[:, 1:]) / (z[:, 0] @ z[:, 0])
        adjust.append([name, *np.round(100 * np.expm1(2 * slopes), 4)])
    errors = []
    for name, design in [
        ("mean", season[:, 0:1]),
        ("interval", np.column_stack([season[:, 0], slow])),
        ("processor", np.column_stack([season[:, 0], state])),
        ("processor_interval", np.column_stack([season[:, 0], state, slow])),
        ("annual", season),
        ("annual_processor_interval", np.column_stack([season, state, slow])),
    ]:
        y = np.column_stack([temp, xa, rms])
        for tag, use in [("both", np.ones(len(t), bool)), ("X", state == 1)]:
            if tag == "X" and "processor" in name:
                continue
            early = train & use
            later = ~train & use
            pred = design[later] @ np.linalg.lstsq(design[early], y[early], rcond=None)[0]
            errors.append(
                [
                    tag,
                    name,
                    early.sum(),
                    later.sum(),
                    *np.round(np.sqrt(np.mean((y[later] - pred) ** 2, axis=0)), 7),
                ]
            )
    return fits, adjust, errors, age, points


def switches(cache):
    cache.mkdir(exist_ok=True, parents=True)
    for row in read(HERE / "clock_tapes.csv"):
        path = cache / Path(row["file"]).name
        if not path.exists():
            url = "https://data.darts.isas.jaxa.jp/pub/apollo/pse/" + row["file"]
            subprocess.run(
                ["curl", "-fsSL", "--retry", "2", "--max-time", "180", url, "-o", path], check=True
            )
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(path.name)
        row["utc"] = SWITCHES[path.name]
        center = datetime.fromisoformat(row["utc"])
        rms, b = scans(frames(cache, row))
        x = b[:, 24, 3] >= 64
        starts = np.flatnonzero(x[:-1] != x[1:]) + 1
        if len(starts) != (2 if path.name == "wtn.6.22" else 1):
            raise ValueError(f"Check processor changes in {path.name}")
        for minutes in (15, 30, 60):
            for i, idx in enumerate(np.split(np.arange(len(b)), starts)):
                # Keep the same receiver on both sides, even if it shortens a window.
                pivot = idx[0] if i else idx[-1]
                ms = b[idx, 24, 0]
                keep = (abs(ms - b[pivot, 24, 0]) < minutes * 60000) & (b[idx, 0, 1] == b[pivot, 0, 1])
                group = idx[keep]
                v = b[group]
                times = [
                    (center + timedelta(milliseconds=int(n))).isoformat(timespec="milliseconds")
                    for n in v[[0, -1], 24, 0]
                ]
                yield [
                    path.name,
                    minutes,
                    i,
                    *times,
                    int(v[0, 0, 1]),
                    "X" if x[pivot] else "Y",
                    len(v),
                    *np.median(v[:, [24, 46, 53], 3], axis=0),
                    *duration(v, 2, 6),
                    round(np.median(rms[group]), 7),
                ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--event-cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    rows = list(nights(root, args.cache))
    fits, adjust, errors, age, points = compare(rows)
    events = switches(args.event_cache or args.cache or root / ".raw")
    tables = [
        (
            "clock_rate",
            "utc processor ab6 at29 at30 scans pairs ppm short_pairs short_ppm clean_rms xa_rms",
            rows,
        ),
        ("clock_residual", "set n at29_r at30_r clean_r xa_r", fits),
        ("clock_adjust", "controls clean_pct xa_pct", adjust),
        ("clock_holdout", "processors model train later at30_rmse xa_rmse clean_rmse", errors),
        ("clock_age", "processor nights sensor degree ppm_per_year", age),
        ("clock_points", "utc processor ppm at29 at30 log_clean log_xa", points),
        (
            "clock_switch",
            "file minutes part first_ab6_utc last_ab6_utc receiver processor scans ab6 at30 al7 pairs ppm clean_rms",
            events,
        ),
    ]
    for name, header, values in tables:
        save(HERE / (name + ".csv"), header.split(), values, args.check)


if __name__ == "__main__":
    main()
