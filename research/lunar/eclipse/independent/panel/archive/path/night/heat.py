"""Match Apollo 15 heat-flow thermocouples to native seismic midnights."""

import csv
import hashlib
import subprocess
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = "https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/data/split/"
DIGESTS = {
    "a15p1f1": "19cdaa250bd274a7a5cc50cea4d56231b03e4bff299188efa6f2c66be37f4b7a",
    "a15p1f3": "f0e8150e8b3450998a6a717244b82e2f60623e6dfa9912ae10703247b2b5ef7c",
    "a15p2f3": "3793c59ef786e411781d11676426030edf6f824b5c94cc49c88e7824cb8dff01",
}
YEAR = 365.2422
EPOCH = datetime(1972, 2, 1)


def source(probe):
    path = HERE / ".raw" / f"{probe}_split.tab"
    path.parent.mkdir(exist_ok=True)
    file = path if path.exists() else path.with_suffix(".part")
    if file != path:
        subprocess.run(["curl", "-fsSL", "--retry", "3", BASE + path.name, "-o", file], check=True)
    if hashlib.sha256(file.read_bytes()).hexdigest() != DIGESTS[probe]:
        raise ValueError(f"Check the archive version for {path.name}")
    if file != path:
        file.replace(path)
    return path


def match(probe, epochs):
    rows = defaultdict(list)
    with source(probe).open() as fp:
        data = csv.DictReader(fp)
        names = [name for name in data.fieldnames if name.startswith(("TG", "TC"))]
        for record in data:
            if int(record["flags"]):
                continue
            t = datetime.fromisoformat(record["Time"].removesuffix("Z"))
            key = t.date()
            rows[key].append((t, [float(record[k]) for k in names]))
    for center, rms in epochs:
        day = center.date()
        near = [
            ((t - center).total_seconds(), v)
            for i in [-1, 0, 1]
            for t, v in rows.get(day + timedelta(days=i), [])
            if -10800 <= (t - center).total_seconds() < 10800
        ]
        span = np.ptp([s for s, _ in near]) if near else 0
        med = [""] * len(names)
        if len(near) >= 3 and span >= 10800:
            med = np.round(np.median([v for s, v in near], axis=0), 6)
        for name, value in zip(names, med):
            yield [center.isoformat(), name, len(near), round(span, 3), rms, value]


def fit(t, y):
    coef = np.linalg.lstsq(t, y, rcond=None)[0]
    return coef, y - t @ coef


def corr(x, y):
    return np.corrcoef(x, y)[0, 1]


def comparison(rows, sensor):
    accepted = [r for r in rows if r[1] == sensor and r[5] != ""]
    days = np.array([(datetime.fromisoformat(r[0]) - EPOCH).total_seconds() / 86400 for r in accepted])
    phase = days * 2 * np.pi / YEAR
    design = np.column_stack((np.ones(len(days)), days / YEAR, np.cos(phase), np.sin(phase)))
    seismic = np.log([r[4] for r in accepted])
    sc, residual = fit(design, seismic)
    temp = np.array([r[5] for r in accepted])
    tc, noise = fit(design, temp)
    lag = np.angle(complex(*tc[2:]) / complex(*sc[2:])) * YEAR / (2 * np.pi)
    peaks = [(31 + np.arctan2(c[3], c[2]) * YEAR / (2 * np.pi)) % YEAR for c in (tc, sc)]
    stats = [
        np.hypot(*tc[2:]),
        *peaks,
        lag,
        corr(temp, design[:, 2]),
        corr(seismic, design[:, 2]),
        corr(temp, seismic),
        corr(noise, residual),
    ]
    for power in (2, 3):
        design = np.column_stack((design, (days / YEAR) ** power))
        stats.append(corr(fit(design, temp)[1], fit(design, seismic)[1]))
    return [sensor, len(temp), *(round(x, 6) for x in stats)]


def main():
    with (HERE / "midnights.csv").open() as fp:
        epochs = [(datetime.fromisoformat(r["utc"]), float(r["median_rms"])) for r in csv.DictReader(fp)]
    rows = [r for probe in DIGESTS for r in match(probe, epochs)]
    with (HERE / "matched.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["utc", "sensor", "readings", "span_s", "rms", "temperature_k"])
        out.writerows(rows)
    with (HERE / "heat.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(
            [
                "sensor",
                "nights",
                "amplitude_k",
                "peak_day0",
                "shz_day0",
                "lag_d",
                "feb_r",
                "shz_feb_r",
                "raw_r",
                "residual_r",
                "quadratic_r",
                "cubic_r",
            ]
        )
        for name in sorted({r[1] for r in rows}):
            out.writerow(comparison(rows, name))


if __name__ == "__main__":
    main()
