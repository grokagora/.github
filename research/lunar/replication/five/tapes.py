# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["xlrd==2.0.2"]
# ///
"""Choose the independent tape with the most margin around each qualified time."""

import argparse
import csv
import hashlib
import io
import subprocess
from collections import Counter

import xlrd

from acquire_data import CACHE, FAMILY, HERE

XLS = "https://darts.isas.jaxa.jp/missions/apollo/Exabyte_filelist_ver.2.xls"
DIGEST = "4e505a0efefdb549c0db0e590617581fd23bde8bf799b14f70338fe8ccb94232"
KEYS = ("pool", "day", "anchor_s", "family", "sign")
FIELDS = (*KEYS, "tape", "md5", "margin_s")


def rows(filename):
    with (HERE / filename).open() as source:
        return list(csv.DictReader(source))


def metadata():
    path = FAMILY / ".raw" / "files.xls"
    if not path.exists():
        path = CACHE / "files.xls"
        if not path.exists():
            subprocess.run(["curl", "-fsSL", "--retry", "3", XLS, "-o", str(path)], check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected JAXA tape index")
    workbook = xlrd.open_workbook(str(path))
    for row in workbook.sheet_by_index(0).get_rows():
        name, digest, _, stations, _, year, _, first, start, last, end = [c.value for c in row[:11]]
        if (not name.startswith("wtns/wtn.") or stations != 12345 or not first
                or last - first > 2 or last < first):
            continue
        yield name.removeprefix("wtns/wtn."), digest, int(year), first+start, last+end


def select(row, index):
    y, d = map(int, row["day"].split("-"))
    t = d*86400 + float(row["anchor_s"])
    entries = [(min(t - lo*86400, hi*86400 - t - 600), name, digest)
               for name, digest, year, lo, hi in index if year == y and lo*86400 <= t <= hi*86400-600]
    if not entries:
        return "", "", ""
    margin, tape, md5 = max(entries)
    return tape, md5, f"{margin:.3f}"


def targets():
    index = tuple(metadata())
    calibrated = Counter(r["family"] for r in rows("calibration.csv") if r["meets_rank"] == "1")
    counts = Counter(tuple(r[k] for k in KEYS)
                     for test in ("horizontal.csv", "vertical.csv")
                     for r in rows(test) if r["passes"] == "1")
    for row in rows("selected.csv"):
        key = tuple(row[k] for k in KEYS)
        if row["pool"] == "control" or counts[key] == 2 and calibrated[row["family"]] >= 2:
            yield *key, *select(row, index)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(targets())
    dest = HERE / "tapes.csv"
    if args.check:
        if dest.read_text() != buf.getvalue():
            raise ValueError("Tape selection differs")
    else:
        dest.write_text(buf.getvalue())
