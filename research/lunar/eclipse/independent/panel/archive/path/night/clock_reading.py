"""Predict which of two points in the lunar night produced a short Apollo 15 clip."""

import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256

import numpy as np
from clock_io import HERE, data, save
from obspy import Stream, UTCDateTime, read
from raw import URL, fluctuations

CUT = 0.60
CACHE = HERE / ".raw" / "clock"
CACHE.mkdir(parents=True, exist_ok=True)


def hour(center, station="S15"):
    prefix = "" if station == "S15" else f"{station}-"
    file = CACHE / f"{prefix}{center:%Y-%j-%H}.mseed"
    if not file.exists():
        a = center - timedelta(minutes=30)
        b = center + timedelta(minutes=30)
        base = URL.replace("S15", station)
        url = f"{base}&starttime={a.isoformat()}&endtime={b.isoformat()}&format=miniseed"
        tmp = file.with_suffix(".part")
        subprocess.run(["curl", "-fsSL", "--max-time", "60", "--retry", "3", url, "-o", tmp], check=True)
        if tmp.stat().st_size % 4096:
            raise ValueError(f"Truncated {tmp.name}")
        tmp.replace(file)
    return file


def measure(pair):
    utc, offset = pair
    center = datetime.fromisoformat(utc) + timedelta(days=offset)
    file = hour(center)
    traces = read(str(file), format="MSEED") if file.stat().st_size else Stream()
    digest = sha256(file.read_bytes()).hexdigest()
    result = []
    for minutes in (10, 60, 1):
        segment = traces.slice(
            UTCDateTime(center) - minutes * 30,
            UTCDateTime(center) + minutes * 30,
            nearest_sample=False,
        )
        _, original, _ = fluctuations(segment, "S15")
        score, pred, correct = "", "", ""
        if len(original) >= 3 * minutes:
            score = np.median(original)
            pred = "early" if score > CUT else "late"
            correct = int((score > CUT) == (offset < 0))
        result.append(
            [utc, offset, center.isoformat(), minutes, len(original), score, pred, correct, digest]
        )
    return result


def compare(values):
    for minutes in (10, 60, 1):
        for offset in (-4.5, 4.5):
            valid = [r for r in values if r[3] == minutes and r[1] == offset and r[7] != ""]
            if not valid:
                continue
            right = sum(r[7] for r in valid)
            yield [
                minutes,
                offset,
                len(valid),
                right,
                right / len(valid),
                *np.quantile([r[5] for r in valid], [0, 0.5, 1]),
            ]


def main():
    records = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(measure, [(r["utc"], d) for r in data for d in (-4.5, 4.5)]):
            records.extend(result)
    save(
        "clock_readings.csv",
        "midnight_utc offset center_utc minutes blocks score label correct sha256",
        records,
    )
    save(
        "clock_scores.csv",
        "minutes offset n right accuracy min_score median_score max_score",
        compare(records),
    )


if __name__ == "__main__":
    main()
