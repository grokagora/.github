"""Write the date-rank crosswalk and compare the published timing references."""

import csv
import gzip
import hashlib
import io
import runpy
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
PLAN = runpy.run_path(str(HERE / "plan.py"))
FIELDS = ("start_row", "start_utc", "end_utc", "nominal_day", "nominal_type",
          "label_row", "proposed_type", "n_windows", "n_labels")
SHALLOW = ("event", "origin_utc", "label_row", "old_window_s", "proposed_row", "new_window_s")


def read_source():
    raw = gzip.decompress((HERE / "sp15.csv.gz").read_bytes())
    if hashlib.sha256(raw).hexdigest() != PLAN["DIGEST"]:
        raise ValueError("S15 checksum mismatch")
    rows = list(csv.DictReader(io.StringIO(raw.decode("ascii"))))
    keys = [(int(r["YYYY"]), int(r["DOY"])) for r in rows]
    valid = [datetime.strptime(r["Start"], "%d/%m/%Y %H:%M") for r in rows if r["Start"] != "NaT"]
    if keys != sorted(keys) or valid != sorted(valid):
        raise ValueError("Date sequences not monotone")
    for n, r in enumerate(rows, 1):
        if int(r["ID"]) != n or r["Station"] != "15" or (n > len(valid)) != (r["Start"] == "NaT"):
            raise ValueError(f"Unexpected row {n}")
    return rows


def crosswalk(times, labels):
    for day, entries in times.items():
        n, m = len(entries), len(labels[day])
        for i, (window, a, b) in enumerate(entries):
            label = labels[day][i] if n == m else {}
            nominal = datetime(int(window["YYYY"]), 1, 1) + timedelta(days=int(window["DOY"])-1)
            yield (window["ID"], (day+timedelta(seconds=a)).isoformat(),
                   (day+timedelta(seconds=b)).isoformat(), nominal.date().isoformat(),
                   window["Type"], label.get("ID", ""), label.get("Type", ""), n, m)


def distance(label, t):
    a, b = [datetime.strptime(label[k], "%d/%m/%Y %H:%M") for k in ("Start", "End")]
    return int(max((a-t).total_seconds(), (t-b).total_seconds(), 0))


def shallow(times, labels):
    starts = defaultdict(list)
    with (HERE / "table_a1.csv").open() as source:
        for record in csv.DictReader(source):
            t = datetime.fromisoformat(record["start_utc"])
            starts[t.date()].append((record["event"], t))
    for day, group in labels.items():
        for i, label in enumerate(group):
            if label["Type"] != "7":
                continue
            (event, time), = starts[day.date()]
            new_id, new_distance = "", ""
            if len(group) == len(times[day]):
                window = times[day][i][0]
                new_id = window["ID"]
                new_distance = distance(window, time)
            yield (event, time.isoformat(), label["ID"], distance(label, time), new_id, new_distance)


def tables():
    times, labels = PLAN["groups"](read_source())
    yield "crosswalk.csv", PLAN["table"](FIELDS, crosswalk(times, labels))
    yield "timing.csv", PLAN["table"](SHALLOW, shallow(times, labels))
    rows = PLAN["select"](PLAN["pairs"](times, labels))
    yield "sample.csv", PLAN["table"](PLAN["FIELDS"], rows)


if __name__ == "__main__":
    for name, result in tables():
        if name != "sample.csv":
            (HERE / name).write_text(result)
