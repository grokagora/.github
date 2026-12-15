"""Audit the August and November alignments against published event and instrument tables."""

import argparse
import csv
import hashlib
import io
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
import catalog

CACHE = ROOT / ".raw"
AUGUST = "1975-08-09"
NOVEMBER = datetime(1975, 11, 1, 0, 10, 46, 250000)
BEGIN = NOVEMBER - timedelta(minutes=30)
END = NOVEMBER + timedelta(seconds=1740)
FILES = {
    "levent.1008c": (3560482, "9309bd709ec74d7cdd7730966155278f02b9143f87299f6dfa152ba75d4f8b0a"),
    "11_CatalogueForDifferentCriteria.zip": (
        16809589, "dd97d0f0c7991cc7d7575ecec000255b8352f68f65b7cf6f40fb15a6b1f764d7"),
    "glitches.zip": (15715187, "7278ac65c926e88d14748ee6a2ff32c17fb6fde84b3ecf20fbec5a6fcd12566d"),
}


def sources(fetch):
    for name, (record, digest) in FILES.items():
        path = CACHE / name
        if not path.exists() and fetch:
            CACHE.mkdir(exist_ok=True)
            curl = ["curl", "-fsSL", "--retry", "2", "--max-time", "180"]
            record_url = f"https://zenodo.org/api/records/{record}"
            files = json.loads(subprocess.check_output([*curl, record_url]))["files"]
            item, = [f for f in files if f["key"] == name or len(files) == 1]
            subprocess.run([*curl, item["links"]["self"], "-o", path], check=True)
        with path.open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != digest:
                raise ValueError(f"Checksum mismatch for {name}")


def long_period():
    raw = (CACHE / "levent.1008c").read_text().splitlines()
    starts = Counter(f"19{s[2:4]}-{s[5:8]}-{s[9:13]}" for s in raw)
    with (ROOT.parents[1] / "events.csv").open() as file:
        expanded = Counter(row["event"] for row in csv.DictReader(file))
    if starts != expanded + Counter({"1976-310-1414": 1}):
        raise ValueError("Unexpected change in long-period start times")
    print(f"{len(raw)} rows, {len(starts)} distinct times")
    for line in raw:
        if line.startswith(("  75 221 ", "  75 304 ", "  75 305 ")):
            print(line.rstrip())


def worksheet(data):
    with ZipFile(io.BytesIO(data)) as sheet:
        shared = ElementTree.fromstring(sheet.read("xl/sharedStrings.xml"))
        strings = ["".join(t.itertext()) for t in shared]
        rows = ElementTree.fromstring(sheet.read("xl/worksheets/sheet1.xml"))
    for row in rows.findall(".//{*}row")[1:]:
        cells = []
        for cell in row:
            value = cell.findtext("{*}v")
            cells.append(strings[int(value)] if cell.get("t") == "s" else value)
        yield cells


def s_wave():
    with ZipFile(CACHE / "11_CatalogueForDifferentCriteria.zip") as archive:
        for name in sorted(archive.namelist()):
            if not name.startswith("11_") or not name.endswith(".xlsx"):
                continue
            entries = list(worksheet(archive.read(name)))
            print(Path(name).name, len(entries))
            for cluster, station, date, ts in entries:
                if cluster == "A7" or date.startswith(("1975-221-", "1975-304-", "1975-305-")):
                    print(cluster, station, date, f"{float(ts):.1f}")


def equipment_tables():
    with ZipFile(CACHE / "glitches.zip") as archive:
        for name in archive.namelist():
            if not name.endswith((".csv", ".zip")):
                continue
            data = archive.read(name)
            # One Apollo 16 component is packed separately inside the archive.
            if name.endswith(".zip"):
                with ZipFile(io.BytesIO(data)) as inner:
                    item, = inner.namelist()
                    data = inner.read(item)
            yield csv.reader(io.TextIOWrapper(io.BytesIO(data), encoding="utf-8"))


def midnight(fetch):
    if not fetch and any(not (catalog.CACHE / f"sp{sta}.csv").exists() for sta in catalog.DIGESTS):
        raise FileNotFoundError("Short-period tables missing. Run once with --fetch.")
    print(f"Cross-midnight check, {BEGIN} to {END} UTC")
    for source, rows in catalog.catalogs():
        hits = [(a, b, key, kind) for a, b, key, kind in rows if a <= END and b >= BEGIN]
        print(source, len(hits))
        for a, b, key, kind in hits:
            print(key, kind, a, b)


def equipment():
    counts = Counter()
    overlaps = []
    for rows in equipment_tables():
        header = next(rows)
        if header[0] == "date":
            for row in rows:
                counts["command", row[-1], row[0][:10]] += 1
                when = datetime.fromisoformat(row[0].removesuffix("Z"))
                if BEGIN <= when <= END:
                    overlaps.append(row)
            continue
        for row in rows:
            begin, end = row[2][:10], row[3][:10]
            if begin < AUGUST <= end:
                raise ValueError("Glitch crosses into the target date")
            counts["glitch", row[6], begin] += 1
            if end >= "1975-10-31" and begin <= "1975-11-01":
                if datetime.fromisoformat(row[3]) >= BEGIN and datetime.fromisoformat(row[2]) <= END:
                    overlaps.append(row)
                if begin == "1975-11-01":
                    print(row[0], row[2], row[3])

    print("Cross-midnight instrument overlaps", len(overlaps), *overlaps)

    print("table,station,total_rows,before,on_date,after")
    for kind in ("glitch", "command"):
        for station in ("12", "14", "15", "16"):
            dates = {d: n for (k, s, d), n in counts.items() if (k, s) == (kind, station)}
            print(kind, station, sum(dates.values()), max(d for d in dates if d < AUGUST),
                  dates.get(AUGUST, 0), min(d for d in dates if d > AUGUST), sep=",")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="download missing supplements")
    args = parser.parse_args()
    sources(args.fetch)
    long_period()
    s_wave()
    midnight(args.fetch)
    equipment()
