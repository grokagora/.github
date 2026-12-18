"""Compare the timing of the S15 vertical channels with recorded lunar impacts."""

import argparse
import subprocess
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

import numpy as np
from clock_io import HERE, data, rows, save
from coherence import AXES, BANDS, HZ, coefficients, cross, pairs, recording
from obspy import UTCDateTime, read
from spectrum import slope

OUT = Path(__file__).resolve().parent
CATALOG = HERE.parents[5] / "events.csv"
EVENTS = {
    "15LM": ("1971-08-03T03:03:37", "89db231df452b883afcb976974ce209cb4109fa4fd2a1f7bf1da27e9a184fc40"),
    "16S": ("1972-04-19T21:02:04", "2d9047842d51042f4a3fe6a2fc65213f282cc0c73a13c7734b9595a3d0b35737"),
    "17S": ("1972-12-10T20:32:42", "72c4d38b9f2bc075677e3303d66e79c368183638b4dd860c0123166a95a3f086"),
    "17LM": ("1972-12-15T06:50:21", "638d47691988c0730be7f522875f2fb3c8900e1d6be8e14949fd85593fd056ea"),
}
RANGES = {**BANDS, "overlap": (HZ >= 3) & (HZ < 3.3125)}


def artificial(cache, name):
    stamp, digest = EVENTS[name]
    center = datetime.fromisoformat(stamp)
    path = cache / f"{name}.mseed"
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        a, b = [(center + timedelta(minutes=j)).isoformat() for j in (-60, 120)]
        url = (
            "https://service.iris.edu/fdsnws/dataselect/1/query?net=XA&sta=S15&cha=SHZ,MHZ"
            f"&starttime={a}&endtime={b}&format=miniseed"
        )
        tmp = path.with_suffix(".part")
        subprocess.run(["curl", "-fsSL", "--max-time", "90", "--retry", "2", url, "-o", tmp], check=True)
        if sha256(tmp.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} download changed")
        tmp.replace(path)
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{name} digest")
    traces = read(str(path), format="MSEED")
    if {(t.id, t.stats.sampling_rate) for t in traces} != {
        ("XA.S15..SHZ", 53),
        ("XA.S15.00.MHZ", 6.625),
    }:
        raise ValueError(f"{name} unexpected channels")
    return traces.select(channel="SHZ"), traces.select(channel="MHZ")


def measure(a, b, start=None, seconds=0):
    if start is not None:
        t = UTCDateTime(start)
        a = a.slice(t, t + seconds, nearest_sample=False)
        b = b.slice(t, t + seconds, nearest_sample=False)
    windows = list(pairs(a, b))
    n = sum(len(s) for s, _ in windows)
    if n < 60:
        return n, None
    s, m = (np.vstack(v) for v in zip(*windows, strict=True))
    u, v = coefficients(s), coefficients(m)
    power = (np.mean(abs(u) ** 2, axis=0), np.mean(abs(v) ** 2, axis=0))
    return n, (*cross(u, v), *power)


def compare(c, ref, mask):
    if c is None:
        return [""] * 6
    r = ref[mask]
    out = []
    for z in c[:2]:
        v = z[mask]
        dot = np.real(np.vdot(r, v))
        out.extend(
            [
                np.mean(abs(v) ** 2),
                dot / (np.linalg.norm(r) * np.linalg.norm(v)),
                dot / np.vdot(r, r).real,
            ]
        )
    return out


def controls(cache):
    records = []
    for name, (stamp, _) in EVENTS.items():
        a, b = artificial(cache, name)
        for minutes in (-60, 0, 60):
            start = datetime.fromisoformat(stamp) + timedelta(minutes=minutes)
            n, c = measure(a, b, start, 3600)
            records.append((name, stamp, minutes, n, c))
    ref = next(c[0] for name, _, offset, _, c in records if name == "16S" and offset == 0)
    results = []
    for name, stamp, minutes, n, c in records:
        for band, mask in RANGES.items():
            power = [p[mask].mean() for p in c[2:]] if c is not None else ["", ""]
            results.append([name, stamp, minutes, n, band, *compare(c, ref, mask), *power])
    save(
        OUT / "impact_controls.csv",
        "event utc offset_min blocks band " + METRICS + " shz_power mhz_power",
        results,
    )
    return ref


METRICS = "msc similarity projection shift_msc shift_similarity shift_projection"


def catalog():
    if (
        sha256(CATALOG.read_bytes()).hexdigest()
        != "3c70c40c2b4dc03078102c33c2bfa4e536d5a3917b1ad1e5f83d13cd9a9046db"
    ):
        raise ValueError("Expanded catalog extract changed")
    return [
        (datetime.strptime(r["event"], "%Y-%j-%H%M"), r)
        for r in rows(CATALOG)
        if r["updated"] in ("C", "A")
    ]


def fits(nights):
    for mode in ("00", "01"):
        group = [r for r in nights if r[1] == mode]
        x = np.array([r[2] for r in group])
        for name, j in [("similarity", 6), ("projection", 7)]:
            y = np.array([r[j] for r in group])
            shift = np.array([r[j + 3] for r in group])
            yield [
                mode,
                name,
                len(y),
                np.median(y),
                np.median(shift),
                (y > shift).sum(),
                np.corrcoef(x, y)[0, 1],
                2 * slope(x, y),
            ]


def analyze(cache, impacts):
    ref = controls(impacts)
    meta = {r["utc"]: r for r in rows("components.csv") if r["channel"] == "MHZ"}
    events = catalog()
    meteor = [d for d, r in events if r["updated"] == "C" and "15LPZ" in r["visible"].split()]
    nights, edges, halves = [], [], []
    for row in data:
        utc = row["utc"]
        t = datetime.fromisoformat(utc)
        mode = meta[utc]["mode"]
        center = UTCDateTime(t)
        x = np.cos(2 * np.pi * (t - datetime(1972, 2, 1)).total_seconds() / (86400 * 365.2422))
        a = recording(cache / f"{t:%Y-%j}.mseed", center, row["sha256"], ("SHZ",), "", 53)
        axes = recording(cache / f"axes-{t:%Y-%j}.mseed", center, meta[utc]["sha256"], AXES, mode, 6.625)
        b = axes.select(channel="MHZ")
        hits = [e for e in meteor if -10800 <= (e - t).total_seconds() < 10800]
        n, c = measure(a, b)
        nights.append([utc, mode, x, n, len(hits), *compare(c, ref, BANDS["low"])])
        for e in hits:
            for j in (-30, 0, 30):
                start = e + timedelta(minutes=j)
                n, c = measure(a, b, start, 1800)
                edges.append([utc, e.isoformat(), j, n, *compare(c, ref, BANDS["low"])])
        for j in range(-180, 180, 30):
            start = t + timedelta(minutes=j)
            n, c = measure(a, b, start, 1800)
            nearby = [
                r["event"] + "/" + r["updated"] + r["cluster"]
                for d, r in events
                if -1800 <= (d - start).total_seconds() < 1800
            ]
            halves.append([utc, start.isoformat(), n, " ".join(nearby), *compare(c, ref, BANDS["low"])])
    if len(nights) != 76:
        raise ValueError("Expected 76 nights")
    save(OUT / "impact_nights.csv", "utc mode feb blocks hits " + METRICS, nights)
    save(OUT / "impact_edges.csv", "utc event offset_min blocks " + METRICS, edges)
    save(OUT / "impact_intervals.csv", "utc begin blocks nearby_A_C " + METRICS, halves)
    save(OUT / "impact_fits.csv", "mode score n median shifted above feb_r feb_difference", fits(nights))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".raw"))
    parser.add_argument("--impacts", type=Path, default=Path(".raw/impacts"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    analyze(args.cache, args.impacts)
