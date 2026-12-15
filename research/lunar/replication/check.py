"""Verify the frozen A7 selections and replay decisions without raw waveforms."""

import csv
import hashlib
import math
from bisect import bisect_left
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).parent
LOCKS = {
    "protocol.md": "c43910db4d2f02bd2ff563a0694bc97bac30f7e408acd6150dc38b948c117cfe",
    "picks.csv": "a31a58764ecd85733aa43e9f50e4c1faee3fb493280ef36ade2b2fcdb2242947",
    "coda-protocol.md": "f0ad4d5c7fd17fb10f851dc8d059d9557a5bdc2005efeaf313b6ffda42228676",
    "earlier/protocol.md": "0ab0dd2e504c1234db700bd16e5de6b15a2ccf39fb01a8904b460b1469d5c84c",
    "earlier/picks.csv": "4ce266c794a8650c7e57818aa77e9a581c4813c20afcfd8ca934aacf7e65ef46",
    "earlier/catalog.csv": "172aaac693ac5206ed313628bd57854ff04916c265ad1f5631a2b3fda518a477",
    "signal_a7.py": "70bd9f6f8416eeb1dd5fae3710a2a26f93af6541156688d233e0e4a5e2ff94f4",
}


def rows(name):
    with (ROOT / name).open() as source:
        return list(csv.DictReader(source))


def strong(row, keys, floor):
    return all(float(row[k] or "-inf") >= floor for k in keys)


def tail(row, budget, prefix=""):
    n = int(row[prefix + "shifts"] or 0)
    count = row[prefix + "at_least_as_high"]
    if not count:
        if row[prefix + "tail"]:
            raise ValueError(f"Tail without comparison count at {row['day']}")
        return False
    p = (int(count) + 1) / (n + 1)
    if not 0 <= int(count) <= n or f"{p:.8f}" != row[prefix + "tail"]:
        raise ValueError(f"Invalid tail at {row['day']}")
    return n >= 10000 and p <= .05 / budget


def verify(row, decision, test):
    if int(row[decision]) != int(test):
        raise ValueError(f"{decision} mismatch on {row['day']} at {row['anchor_s']}")


def check_picks(selections, evaluated, starts):
    if len(selections) != len(evaluated):
        raise ValueError("Missing or repeated follow-up")
    seen = {}
    for pick, result in zip(selections, evaluated, strict=True):
        if any(result[key] != value for key, value in pick.items()):
            raise ValueError(f"Follow-up differs from frozen selection on {pick['day']}")
        day, offset = pick["day"], float(pick["anchor_s"])
        t = datetime.strptime(day, "%Y-%j") + timedelta(seconds=offset)
        i = bisect_left(starts, t)
        if min(abs(start - t) for start in starts[i - 1:i + 1]) <= timedelta(minutes=30):
            raise ValueError(f"Catalog overlap at {t}")
        prior = seen.setdefault(day, [])
        if len(prior) >= 3 or any(abs(offset - other) < 1800 for other in prior):
            raise ValueError(f"Invalid spacing or count on {day}")
        prior.append(offset)
        score = (float(pick["s15_z"]) + float(pick["s16_z"])) / math.sqrt(2)
        if abs(score - float(pick["screen"])) > .00002 or score < 4.5:
            raise ValueError(f"Screen mismatch at {t}")
        if not strong(pick, ("s15_z", "s16_z"), 2.5):
            raise ValueError(f"Weak single-station score at {t}")


def main():
    for path, digest in LOCKS.items():
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Frozen file changed at {path}")
    starts = sorted(datetime.strptime(r["event"], "%Y-%j-%H%M") for r in rows("../events.csv"))
    initial = rows("replication.csv")
    earlier = rows("earlier/results.csv")
    unlisted = [r for r in earlier if r["kind"] == "unlisted"]
    check_picks(rows("picks.csv"), initial, starts)
    check_picks(rows("earlier/picks.csv"), unlisted, starts)
    controls = rows("controls.csv")
    for row in [*initial, *controls, *rows("comparison.csv"), *rows("coincidences.csv")]:
        passed = tail(row, 60) and strong(row, ("s12_z", "s14_z"), 2.5)
        verify(row, "pass_replication", passed)
    coda = rows("coda.csv")
    for row in coda:
        passed = tail(row, 155) and strong(row, ("s12_z", "s15_z", "s16_z"), 3)
        verify(row, "pass_coda", passed)
    for row in earlier:
        three = (tail(row, 75) and strong(row, ("s15_z", "s16_z"), 3)
                 and float(row["screen"]) >= 8 and strong(row, ("s12_early_z",), 4)
                 and strong(row, ("s12_coda_z", "s15_coda_z", "s16_coda_z"), 3))
        four = tail(row, 75, "four_") and strong(row, ("s12_max", "s14_max"), 2.5)
        verify(row, "three_stations", three)
        verify(row, "four_stations", four)
    counts = (
        len(starts), len(initial), sum(int(r["pass_replication"]) for r in initial),
        sum(int(r["pass_screen"]) for r in controls),
        sum(int(r["pass_replication"]) for r in controls),
        sum(int(r["pass_coda"]) for r in coda if r["kind"] == "unlisted"),
        len(unlisted), sum(int(r["three_stations"]) for r in unlisted),
        sum(int(r["four_stations"]) for r in unlisted),
    )
    if counts != (13057, 57, 0, 6, 2, 3, 75, 1, 2):
        raise ValueError(f"Unexpected totals {counts}")
    lead, = [r for r in unlisted if r["three_stations"] == r["four_stations"] == "1"]
    key = lead["day"], lead["anchor_s"]
    if key != ("1975-221", "53355.500"):
        raise ValueError(f"Lead changed to {key}")
    audit = [r for r in rows("audit.csv") if (r["day"], r["anchor_s"]) == key]
    if len(audit) != 22 or any(int(r["missing"]) + int(r["rail"]) for r in audit):
        raise ValueError("Unexpected gaps or rail hits at the August lead")
    print("A7 decisions verified across 132 unlisted peaks")


if __name__ == "__main__":
    main()
