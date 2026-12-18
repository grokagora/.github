"""Measure the three mid-period components during the Hadley SHZ windows."""

import csv
import hashlib
import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

import numpy as np
from heat import EPOCH, YEAR, corr, fit
from obspy import read
from raw import CACHE, HERE, URL

CHANNELS = ("MHZ", "MH1", "MH2")


def fetch(t):
    path = CACHE / f"axes-{t:%Y-%j}.mseed"
    if path.exists():
        return path
    CACHE.mkdir(exist_ok=True)
    radius = timedelta(hours=3)
    base = URL.replace("SHZ", ",".join(CHANNELS))
    url = (
        f"{base}&starttime={(t - radius).isoformat()}&endtime={(t + radius).isoformat()}&format=miniseed"
    )
    tmp = path.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--max-time", "120", "--retry", "3", url, "-o", tmp], check=True)
    if tmp.stat().st_size % 4096:
        raise ValueError(f"Truncated {tmp.name}")
    tmp.replace(path)
    return path


def measure(traces):
    blocks = np.concatenate([tr.data[: len(tr) // 66 * 66].reshape(-1, 66) for tr in traces])
    good = blocks != -1
    adjacent = good[:, 1:] & good[:, :-1]
    n = adjacent.sum(1)
    changes = np.where(adjacent, np.diff(blocks.astype(float), axis=1), 0)
    largest = abs(changes).max(1)
    selected = n >= 60
    rms = np.sqrt((changes[selected] ** 2).sum(1) / n[selected])
    peaks = largest[selected]
    values = [len(blocks), int((peaks == 0).sum())]
    for take in [peaks > 0, peaks >= 0, (peaks > 0) & (peaks <= 8)]:
        values.extend([int(take.sum()), round(float(np.median(rms[take])), 9) if take.any() else ""])
    return values


def records(row):
    t = datetime.fromisoformat(row["utc"])
    path = fetch(t)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    groups = defaultdict(list)
    if path.stat().st_size:
        for tr in read(str(path), format="MSEED"):
            if (
                tr.stats.station != "S15"
                or tr.stats.channel not in CHANNELS
                or tr.stats.sampling_rate != 6.625
            ):
                raise ValueError(f"Unexpected data {tr.id}")
            groups[tr.stats.location, tr.stats.channel].append(tr)
    for loc in sorted({k[0] for k in groups} or {""}):
        for ch in CHANNELS:
            traces = groups[loc, ch]
            values = measure(traces) if traces else [0, 0, 0, "", 0, "", 0, ""]
            yield [row["utc"], loc, ch, row["median_rms"], *values, digest]


def scores(rows, index, mode, ch, start, end, exclude):
    if exclude:
        rows = [r for r in rows if not r[0].startswith(exclude)]
    matched = [
        r for r in rows if r[1] == mode and r[2] == ch and start <= r[0] < end and r[index] >= 1080
    ]
    result = [mode, ch, start, end, exclude, {6: "varying", 8: "all", 10: "clean"}[index], len(matched)]
    if len(matched) < 6 or any(r[index + 1] == 0 for r in matched):
        return result + [""] * 4
    t = np.array(
        [(datetime.fromisoformat(r[0]) - EPOCH).total_seconds() / (86400 * YEAR) for r in matched]
    )
    shz = np.log([float(r[3]) for r in matched])
    mh = np.log([r[index + 1] for r in matched])
    x = np.cos(2 * np.pi * t)
    design = np.column_stack([np.ones(len(t)), t, x, np.sin(2 * np.pi * t)])
    residuals = fit(design, np.column_stack([shz, mh]))[1]
    vals = [corr(x, shz), corr(x, mh), corr(shz, mh), corr(*residuals.T)]
    return result + [round(float(v), 6) for v in vals]


def main():
    with (HERE / "midnights.csv").open() as fp, ThreadPoolExecutor(3) as pool:
        nights = list(csv.DictReader(fp))
        list(pool.map(fetch, [datetime.fromisoformat(r["utc"]) for r in nights]))
    rows = [r for night in nights for r in records(night)]
    with (HERE / "components.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(
            [
                "utc",
                "mode",
                "channel",
                "shz",
                "blocks",
                "constant",
                "n",
                "rms",
                "n_all",
                "all_rms",
                "n_clean",
                "clean_rms",
                "sha256",
            ]
        )
        out.writerows(rows)
    with (HERE / "axes.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(
            [
                "mode",
                "channel",
                "start",
                "end_exclusive",
                "excluded",
                "screen",
                "nights",
                "shz_feb",
                "axis_feb",
                "paired_r",
                "residual_r",
            ]
        )
        for mode in ("00", "01"):
            for ch in CHANNELS:
                for start, end, exclude in [
                    ("1971", "1978", ""),
                    ("1971", "1972-04-22", ""),
                    ("1972-04-22", "1975", ""),
                    ("1975", "1978", ""),
                    ("1971", "1978", "1974-09-16"),
                ]:
                    for i in [6, 8, 10]:
                        out.writerow(scores(rows, i, mode, ch, start, end, exclude))


if __name__ == "__main__":
    main()
