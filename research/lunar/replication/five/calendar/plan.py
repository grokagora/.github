"""Rejoin the two sorted calendar columns without using class labels."""

import csv
import hashlib
import io
import subprocess
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIGEST = "b960fb4e1f2e673f2ab1b75c5a6c423b038bc459c4148c302b1bce3c2b874dae"
URL = "https://zenodo.org/records/8373651/files/S15_New_MQ_SP.csv"
FIELDS = ("day", "window_id", "label_id", "begin_s", "end_s", "original", "proposed")


def source():
    path = HERE.parents[1] / ".raw/sp15.csv"
    data = path.read_bytes() if path.exists() else subprocess.check_output(
        ["curl", "-fsSL", "--max-time", "90", URL])
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected S15 file")
    return list(csv.DictReader(io.StringIO(data.decode("ascii"))))


def groups(rows):
    times, labels = defaultdict(list), defaultdict(list)
    for row in rows:
        day = datetime(int(row["YYYY"]), 1, 1) + timedelta(days=int(row["DOY"]) - 1)
        labels[day].append(row)
        if row["Start"] == "NaT":
            continue
        a, b = [datetime.strptime(row[k], "%d/%m/%Y %H:%M") for k in ("Start", "End")]
        d = datetime(a.year, a.month, a.day)
        times[d].append((row, int((a-d).total_seconds()), int((b-d).total_seconds())))
    return times, labels


def pairs(times, labels):
    for day, entries in times.items():
        if len(entries) != len(labels[day]):
            continue
        for (window, a, b), label in zip(entries, labels[day], strict=True):
            yield (day.strftime("%Y-%j"), window["ID"], label["ID"], a, b,
                   window["Type"], label["Type"])


def select(joined):
    excluded = {"1975-221", "1976-071", "1977-118", *(f"1977-{j}" for j in range(146, 154))}
    for name in ("matches", "coverage"):
        with (HERE.parent / "short" / f"{name}.csv").open() as f:
            excluded.update(r["date"] for r in csv.DictReader(f))
    choices = {}
    for pair in joined:
        day, _, _, _, end, original, proposed = pair
        if day < "1975" or day in excluded or end >= 86400:
            continue
        if {original, proposed} == {"2", "3"}:
            choices.setdefault(day, pair)
    selected = []
    for group in ("2", "3"):
        candidates = [p for p in choices.values() if p[-1] == group]
        candidates.sort(key=lambda p: hashlib.sha256(p[0].encode("ascii")).digest())
        selected.extend(candidates[:20])
    return sorted(selected)


def table(header, rows):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue()


if __name__ == "__main__":
    print(table(FIELDS, select(pairs(*groups(source())))), end="")
