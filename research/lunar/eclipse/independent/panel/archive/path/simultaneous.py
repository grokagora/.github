"""Check the unattended Apollo solar cells on the same UTC clocks as the visits."""

import argparse
import csv
import hashlib
import io
import sys
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

import shield_raw as pse

EPOCH = datetime(1970, 12, 31)
IDENTITY = {12: "10010", 14: "10110", 15: "10011"}
DATES = [
    ("alignment", "1971-02-06T12:01:00", ["12.3.98", "14.1.1"]),
    ("level", "1971-08-01T17:10:43", ["12.4.100", "14.1.177", "15.1.1"]),
    ("totality", "1971-08-06T19:45:00", ["12.4.105", "14.2.3", "15.1.7"]),
    ("sunlight", "1971-08-06T22:20:00", ["12.4.105", "14.2.3", "15.1.7"]),
]
MD5 = {
    "12.3.98": "f3375fae4409163114c38870489d8887",
    "12.4.100": "33a597e3d6b6a41551332f57a4c9cf2c",
    "12.4.105": "62c6bfc178becff948a0bce673a49549",
    "14.1.1": "bdadeae9b7efa1b5e7e3c04eb7b37f89",
    "14.1.177": "57caca243116c8e49620e4495330e410",
    "14.2.3": "dd50b80fc70833ac00087ca5e397268a",
    "15.1.1": "5628e67a3318e8372d387a675833572e",
    "15.1.7": "214537499e428b7103d0e4c1c88167dc",
}


def extract(name, center):
    site = int(name[:2])
    path = pse.fetch({"file": f"p{site}s/pse.a{name}", "md5": MD5[name]})
    tape = path.read_bytes()
    start = (center - EPOCH) // timedelta(milliseconds=1) - 300000
    previous = None
    samples = []
    frames = ids = 0
    for offset in range(0, len(tape), 19456):
        kind, station, _, _, year, fmt, _, flags = pse.HEADER.unpack_from(tape, offset)
        if (kind, station, year, fmt) != (1, site, 1971, 0):
            raise ValueError(f"Bad header at {path.name} byte {offset}")
        block = memoryview(tape)[offset + 16 : offset + 19456]
        for i, (high, low, sync, data) in enumerate(pse.FORMATS[fmt].iter_unpack(block)):
            ms = ((high & 0x7FFFFFFF) << 4) + (low >> 28)
            if not start <= ms < start + 600000:
                continue
            rx, slot = low >> 24 & 15, sync >> 1 & 127
            error = pse.invalid(flags, i, high, low, sync, data)
            if error or slot >= 90:
                raise ValueError(f"{path.name} {ms}: {error or 'counter'}")
            if previous:
                t, r, s = previous
                if not (600 <= ms - t <= 608 and rx == r and slot == (s + 1) % 90):
                    raise ValueError(f"Discontinuity in {path.name} at {ms}")
            previous = ms, rx, slot
            frames += 1
            if 1 <= slot <= 5:
                if sync & 1 != int(IDENTITY[site][slot - 1]):
                    raise ValueError(f"Station mismatch in {path.name} at {ms}")
                ids += int(slot == 5 and frames >= 5)
            if slot in pse.SOLAR:
                stamp = (EPOCH + timedelta(milliseconds=ms)).isoformat(timespec="milliseconds")
                samples.append([stamp, site, rx, pse.SOLAR[slot], data >> 22])
    if not 993 <= frames <= 994 or ids < 10:
        raise ValueError(f"Insufficient coverage in {path.name}")
    return samples, frames, ids, path.name, hashlib.sha256(tape).hexdigest()


def summarize():
    results = []
    audit = []
    for event, time, sources in DATES:
        readings = []
        for source in sources:
            rows, frames, ids, file, digest = extract(source, datetime.fromisoformat(time))
            readings.extend(rows)
            _, site, rx, _, _ = rows[0]
            line = [event, time, site, rx, frames, ids, len(rows)]
            for channel in pse.SOLAR.values():
                data = [v for _, _, _, ch, v in rows if ch == channel]
                line.extend([len(data), min(data), median(data), max(data)])
            audit.append(line + [file, digest])
        results.extend([event, *r] for r in sorted(readings))
    return results, audit


def save(name, header, rows, check):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    data = output.getvalue().encode()
    target = HERE / name
    if check:
        if target.read_bytes() != data:
            raise ValueError(f"Replay differs from {name}")
    else:
        target.write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.cache:
        pse.CACHE = args.cache
    readings, audit = summarize()
    save("simultaneous.csv", "event utc site receiver channel count", readings, args.check)
    save(
        "simultaneous_audit.csv",
        "event center_utc site receiver frames complete_ids solar_samples "
        "ax4_n ax4_min ax4_median ax4_max ax5_n ax5_min ax5_median ax5_max "
        "ax6_n ax6_min ax6_median ax6_max file sha256",
        audit,
        args.check,
    )
