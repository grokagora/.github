"""Test the fixed Apollo 16 impact signature in 175 other Apollo 15 station hours."""

import argparse
import itertools
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

import numpy as np
from clock_io import HERE, rows, save
from coherence import BANDS, recording
from impact import EVENTS, METRICS, artificial, catalog, compare, measure
from obspy import UTCDateTime, read
from spectrum import slope

OUT = Path(__file__).resolve().parent
REPLICATION = HERE.parents[5] / "replication"
PDS = "https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-apollo_pse/data/xa/continuous_waveform"
XA = "https://service.iris.edu/fdsnws/dataselect/1/query?net=XA&sta=S15&cha=MHZ"


def select():
    hours = [r for r in rows("between_hours.csv") if r["score"]]
    counts = Counter((r["midnight"], int(r["hours"]) > 0) for r in hours)
    chosen = [r for r in hours if min(counts[r["midnight"], side] for side in (True, False)) >= 2]
    sources = rows(OUT / "impact_validation_sources.csv")
    if len(chosen) != 175 or len({r["midnight"] for r in chosen}) != 31:
        raise ValueError("Unexpected number of eligible hours or nights")
    if [r["center"] for r in chosen] != [r["center"] for r in sources]:
        raise ValueError("MHZ inventory does not match the qualifying hours")
    return zip(chosen, sources, strict=True)


def vertical(cache, src):
    name = src["file"]
    center = datetime.fromisoformat(src["center"])
    path = cache / name
    if name.startswith("xa."):
        _, site, _, _, year, day, _, _ = name.split(".")
        url = f"{PDS}/{site}/{year}/{day}/{name}"
        for root in (REPLICATION / ".raw", REPLICATION / "transfer/.raw"):
            if (root / name).is_file():
                path = root / name
                break
    else:
        a, b = [(center + timedelta(minutes=m)).isoformat() for m in (-30, 30)]
        url = f"{XA}&starttime={a}&endtime={b}&format=miniseed"
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        tmp = path.with_suffix(".part")
        subprocess.run(["curl", "-fsSL", "--max-time", "75", "--retry", "2", url, "-o", tmp], check=True)
        if sha256(tmp.read_bytes()).hexdigest() != src["sha256"]:
            raise ValueError(f"{name} download changed")
        tmp.replace(path)
    if sha256(path.read_bytes()).hexdigest() != src["sha256"]:
        raise ValueError(f"{name} digest")
    traces = read(str(path), format="MSEED").sort()
    if any(
        t.id not in {"XA.S15.00.MHZ", "XA.S15.01.MHZ"} or t.stats.sampling_rate != 6.625 for t in traces
    ):
        raise ValueError(f"Unexpected channel or rate in {name}")
    if any(t.stats.endtime >= u.stats.starttime for t, u in itertools.pairwise(traces)):
        raise ValueError(f"MHZ overlap in {name}")
    return traces


def ranks(intervals):
    eligible = [r for r in intervals if r[5] >= 60]
    for label, col in [("aligned", 8), ("shifted", 11)]:
        ordered = sorted(eligible, key=lambda r: (-r[col], r[3]))
        for n in (10, 20, len(ordered)):
            hits = [r[6] for r in ordered[:n] if r[6]]
            distinct = {event for group in hits for event in group.split()}
            yield [label, n, len(hits), len(hits) / n, len(distinct), len({r[0] for r in ordered[:n]})]


def night_means(grouped):
    for midnight, sides in sorted(grouped.items()):
        if min(len(side) for side in sides) < 2:
            continue
        t = datetime.fromisoformat(midnight)
        x = np.cos(2 * np.pi * (t - datetime(1972, 2, 1)).total_seconds() / (86400 * 365.2422))
        avg = np.mean([np.mean(side, axis=0) for side in sides], axis=0)
        yield [midnight, len(sides[0]), len(sides[1]), x, *avg]


def annual(nights):
    x, sim, proj, power = np.array([r[3:] for r in nights]).T
    design = np.column_stack((np.ones(len(x)), x))
    for label, values in [("similarity", sim), ("projection", proj), ("log_power", power)]:
        delta = 2 * slope(x, values)
        y = np.column_stack((values, power))
        errors = y - design @ np.linalg.lstsq(design, y, rcond=None)[0]
        fit = [label, len(x), np.corrcoef(x, values)[0, 1], delta]
        if label == "log_power":
            yield [*fit, 100 * np.expm1(delta), "", ""]
        else:
            yield [*fit, "", np.corrcoef(y.T)[0, 1], np.corrcoef(errors.T)[0, 1]]


def analyze(clock, cache, impacts, hourly):
    start = datetime.fromisoformat(EVENTS["16S"][0])
    count, template = measure(*artificial(impacts, "16S"), start, 3600)
    if count != 299:
        raise ValueError("Changed impact reference")
    events = catalog()
    intervals = []
    grouped = defaultdict(lambda: [[], []])
    for row, src in select():
        center = datetime.fromisoformat(row["center"])
        name = f"{center:%Y-%j-%H}.mseed"
        a = recording(clock / name, UTCDateTime(center), row["sha256"], ("SHZ",), "", 53)
        if hourly and src["hourly_sha256"]:
            src = dict(src, file=f"MHZ-{name}", sha256=src["hourly_sha256"])
        b = vertical(cache, src)
        modes = " ".join(sorted({t.stats.location for t in b}))
        accepted = []
        for minutes in (-30, 0):
            t = center + timedelta(minutes=minutes)
            n, c = measure(a, b, t, 1800)
            matches = [
                r["event"] + "/" + r["updated"] + r["cluster"]
                for d, r in events
                if -1800 <= (d - t).total_seconds() < 1800
            ]
            scores = compare(c, template[0], BANDS["low"])
            intervals.append(
                [
                    row["midnight"],
                    row["hours"],
                    row["center"],
                    t.isoformat(),
                    modes,
                    n,
                    " ".join(matches),
                    *scores,
                ]
            )
            if c is not None:
                accepted.append(scores[1:3])
        if accepted and row["mid"]:
            side = int(int(row["hours"]) > 0)
            grouped[row["midnight"]][side].append(
                [
                    *np.mean(accepted, axis=0),
                    np.log(float(row["mid"])),
                ]
            )
    nights = list(night_means(grouped))
    save(
        OUT / "impact_validation.csv",
        "midnight hours center begin mode blocks nearby_A_C " + METRICS,
        intervals,
    )
    save(
        OUT / "impact_validation_ranks.csv",
        "order selected hits rate distinct_catalog_entries nights",
        ranks(intervals),
    )
    save(
        OUT / "impact_validation_nights.csv",
        "midnight early late feb similarity projection log_power",
        nights,
    )
    save(
        OUT / "impact_validation_annual.csv",
        "measure nights feb_r difference power_pct power_r residual_r",
        annual(nights),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clock", type=Path, default=Path(".raw/clock"))
    parser.add_argument("--cache", type=Path, default=Path(".raw/validation"))
    parser.add_argument("--impacts", type=Path, default=Path(".raw/impacts"))
    parser.add_argument(
        "--hourly", action="store_true", help="use EarthScope instead of PDS for 11 hours"
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    analyze(args.clock, args.cache, args.impacts, args.hourly)
