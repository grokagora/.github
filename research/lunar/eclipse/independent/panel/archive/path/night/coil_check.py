"""Reconstruct the frozen candidate list from the supplement and previous attempts."""

from datetime import datetime
from itertools import pairwise

from clock_io import HERE, rows
from receipts import commands


def selected():
    dates = [datetime.fromisoformat(r["utc"]) for r in rows("midnights.csv")]
    stamps = sorted({t for t, code, good, _ in commands(HERE / ".raw") if code == 3 and good})
    attempts = rows("injections.csv") + rows("extended.csv")
    used = {
        datetime.fromisoformat(r[k])
        for r in attempts
        if r["status"] == "ok"
        for k in ("first", "second")
    }
    # The previously cached April 1973 request returned no trace.
    missing = {r["first"] for r in attempts if r["status"] == "missing"}
    previous = None
    for a, b in pairwise(stamps):
        seconds = (b - a).total_seconds()
        if not 20 <= seconds <= 600 or a in used or b in used or a == previous:
            continue
        previous = b
        center = a + (b - a) / 2
        midnight = min(dates, key=lambda d: abs(center - d))
        hours = (center - midnight).total_seconds() / 3600
        if abs(hours) <= 120 and a.isoformat() not in missing:
            yield [
                a.isoformat(),
                b.isoformat(),
                midnight.isoformat(),
                str(round(hours, 5)),
                str(seconds),
            ]


if __name__ == "__main__":
    if list(selected()) != [list(r.values()) for r in rows("coil_candidates.csv")]:
        raise ValueError("Candidate pairs differ from the frozen list")
