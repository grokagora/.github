"""Compare annual changes in ten frequency bands with a shifted spectrum and a cold test."""

import argparse
import csv
import hashlib
import io
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from obspy import UTCDateTime, read

HERE = Path(__file__).resolve().parent
EPOCH = datetime(1972, 2, 1)
STARTS = np.arange(3, 8, 0.5)
WINDOWS = (0, -2, -1, 1, 2)


def records(path):
    with path.open() as fp:
        return list(csv.DictReader(fp))


def save(name, header, rows, check):
    path = HERE / name
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header.split())
    for row in rows:
        writer.writerow([round(float(v), 9) if isinstance(v, (float, np.floating)) else v for v in row])
    if check:
        if path.read_text() != out.getvalue():
            raise ValueError(f"{name} changed")
    else:
        path.write_text(out.getvalue())


def centroid(power, freq):
    return power @ freq / power.sum()


def pulse(stream, command, delay, freq):
    samples = []
    for tr in stream:
        t = tr.stats.starttime - UTCDateTime(command) + np.arange(len(tr)) / 53
        use = (tr.data != -1) & (abs(t) <= 10) & (abs(t - delay) <= 1.00001)
        good = use[1:] & use[:-1]
        samples.append(np.column_stack((t[1:][good] - delay, np.diff(tr.data.astype(float))[good])))
    t, y = np.vstack(samples).T
    if len(y) < 70:
        raise ValueError("Insufficient calibration readings")
    power = []
    for f in freq:
        angle = t * 2 * np.pi * f
        design = np.column_stack((np.ones(len(t)), np.sin(angle), np.cos(angle)))
        _, a, b = np.linalg.lstsq(design, y, rcond=None)[0]
        power.append(a * a + b * b)
    return centroid(np.array(power), freq)


def pulses(root, record, freq):
    first = datetime.fromisoformat(record["first"])
    path = root / ".raw" / f"pulse-{first:%Y-%j-%H%M%S}.mseed"
    if hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError(f"{path.name} digest")
    stream = read(path, format="MSEED")
    return [
        pulse(stream, datetime.fromisoformat(record[k]), float(record[f"delay{i}"]), freq)
        for i, k in enumerate(("first", "second"), 1)
    ]


def profiles(root, stamp, record, station, split):
    from spectrum import BAND, HZ, blocks, spectrum

    prefix = "" if station == "S15" else f"{station}-"
    path = root / ".raw" / f"{prefix}{stamp:%Y-%j}.mseed"
    d, m = blocks(path, record, station)
    keep = abs(d).max(1) <= 8
    if int(record["offset_d"]) and keep.sum() < 1080:
        return None
    d, m = d[keep], m[keep]
    p = spectrum(d, m)[BAND]
    freq = HZ[BAND]
    halves = [centroid(spectrum(d[k::2], m[k::2])[BAND], freq) for k in (0, 1)] if split else ["", ""]
    return len(d), p, halves


def observe(root):
    from spectrum import BAND, HZ

    freq = HZ[BAND]
    rows, controls = [], []
    records15 = records(root / "sampling.csv")
    records16 = [
        r
        for r in records(root / "transfer.csv")
        if r["station"] == "S16" and r["utc"] >= "1977-08" and r["offset_d"] == "0"
    ]
    pairs = {r["utc"]: r for r in records(root / "injections.csv") if r["status"] == "ok"}
    temps = {r["utc"]: float(r["dl07"]) for r in records(root / "heater.csv")}
    original = {r["utc"]: float(r["band3_8"]) for r in records(root / "spectral_nights.csv")}
    for row in records15 + records16:
        date = row["utc"]
        station = row.get("station", "S15")
        offset = int(row["offset_d"])
        if offset and int(row["blocks"]) < 1080:
            continue
        stamp = datetime.fromisoformat(date) + timedelta(days=offset)
        midnight = station == "S15" and not offset
        matched = midnight and date in pairs
        values = profiles(root, stamp, row, station, matched)
        if values is None:
            continue
        n, p, halves = values
        if midnight and not np.isclose(p.sum(), original[date], rtol=0, atol=1e-8):
            raise ValueError(f"Original spectrum changed {date}")
        if matched:
            controls.append([date, *halves, *pulses(root, pairs[date], freq), centroid(p, freq)])
        year = (stamp - EPOCH).total_seconds() / (86400 * 365.2422)
        bands = [p[(freq >= f) & (freq < f + 0.5)].sum() for f in STARTS]
        rows.append(
            [
                station,
                date,
                offset,
                n,
                year,
                np.cos(2 * np.pi * year),
                temps[date] if midnight else "",
                *bands,
            ]
        )
    return rows, controls


def fit(delta, template):
    drift = -np.gradient(template, 0.5)
    results = []
    for shapes in ([template], [drift], [template, drift]):
        basis = np.column_stack(shapes)
        coeff = np.linalg.lstsq(basis, delta, rcond=None)[0]
        residual = delta - basis @ coeff
        results.extend([*coeff, 1 - (residual @ residual) / (delta @ delta)])
    return results


def contrast(delta, template):
    positives = np.maximum(delta, 0)
    share = positives.max() / positives.sum()
    return [
        int((delta > 0).sum()),
        STARTS[delta.argmax()],
        share,
        delta.sum(),
        *fit(delta, template),
        *delta,
    ]


def evaluate(rows):
    by_site = [r for r in rows if r[0] == "S15"]
    bands = np.array([r[7:] for r in by_site])
    x = np.array([r[5] for r in by_site])
    offsets = np.array([r[2] for r in by_site])
    early = np.array([r[1] < "1975" for r in by_site])
    template = bands[(offsets == 0) & early].mean(0)
    for k in WINDOWS:
        for period, mask in (("before", early), ("later", ~early), ("all", offsets == k)):
            use = mask & (offsets == k)
            delta = 2 * np.polyfit(x[use], bands[use], 1)[0]
            yield ["S15", period, k, use.sum(), *contrast(delta, template)]
    use = [r for r in by_site if not r[2] and r[6] not in (0, 303)]
    design = np.array([[1, r[5], r[6], r[4]] for r in use])
    y = np.array([r[7:] for r in use])
    for n, name in [(2, "same"), (3, "temperature"), (4, "temperature_time")]:
        delta = 2 * np.linalg.lstsq(design[:, :n], y, rcond=None)[0][1]
        yield ["S15", name, 0, len(y), *contrast(delta, template)]
    august, september = sorted(r for r in rows if r[0] == "S16")
    delta = np.array(september[7:]) - august[7:]
    yield ["S16", "cold", 0, 2, *contrast(delta, template)]


def main(root, check):
    sys.path.insert(0, str(root))
    rows, controls = observe(root)
    bands = " ".join(f"hz{int(10 * k)}" for k in STARTS)
    save(
        "season_shape.csv", "station midnight offset_d blocks year feb thermometer " + bands, rows, check
    )
    save(
        "season_shape_fit.csv",
        "station period offset_d n positive max_hz share delta "
        "scale scale_fit shift shift_fit both_scale both_shift both_fit " + bands,
        evaluate(rows),
        check,
    )
    save("season_shape_pulses.csv", "utc odd even first second full", controls, check)
    odds, evens, first, second, full = np.array([r[1:] for r in controls]).T
    for a, b in [(odds, evens), (first, second), ((first + second) / 2, full)]:
        print(len(a), round(float(np.corrcoef(a, b)[0, 1]), 5))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    main(args.root.resolve(), args.check)
