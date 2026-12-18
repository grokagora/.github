# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Join the returned soil instrument charts to journal cues by test index."""

import argparse
import hashlib
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from brace import FIRST, PUSH, traces
from match import changes
from motion import HERE, stamp, table
from pause import scan

URL = "https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15lsrp_soil_mechanics/data"
END = {
    "adjacent": 2130,
    "trench": 2231,
    "track": 2338,
    "beside_track": 2425,
    "plate": 2646,
    "wall": 2816,
}


def chart(folder, page):
    for suffix in ("xml", "tab"):
        path = folder / f"{page}.{suffix}"
        if not path.exists():
            src = f"{URL}/a15_smss_71_m016935_{page:03d}.{suffix}"
            subprocess.run(["curl", "-fsSL", "--retry", "3", src, "-o", path], check=True)
    label = ET.parse(folder / f"{page}.xml")
    column = next(f for f in label.findall(".//{*}Field_Character") if f.findtext("{*}name") == "LOAD")
    if column.findtext("{*}unit") != "Newton":
        raise ValueError("Check load units")
    start = int(column.findtext("{*}field_location")) - 1
    length = int(column.findtext("{*}field_length"))
    data = (folder / f"{page}.tab").read_bytes()
    loads = [float(r[start : start + length]) for r in data.splitlines()]
    if len(loads) != int(label.findtext(".//{*}records")):
        raise ValueError("Check record count")
    return [
        label.findtext(".//{*}start_date_time"),
        len(loads),
        max(loads),
        hashlib.sha256(data).hexdigest(),
    ]


def replay(cache, check):
    cache.mkdir(parents=True, exist_ok=True)
    (t, sp, lp), _ = traces()
    x, rail = changes(sp, lp)
    x[rail] = np.nan
    rows = []
    for page, (event, end) in enumerate(END.items(), 11):
        minute, sec = divmod(end, 100)
        lo = FIRST[event]
        hi = PUSH + minute * 60 + sec
        centers = np.arange(lo - 3, hi + 4)
        scores, _ = scan(t, x[:, 0], centers - 5, 10, 0.8)
        if not np.all(np.isfinite(scores)):
            raise ValueError("Check coverage")
        rows.append(
            [
                page - 9,
                page,
                event,
                stamp(lo),
                stamp(hi),
                round(scores[3], 5),
                stamp(centers[scores.argmax()]),
                round(scores.max(), 5),
                *chart(cache, page),
            ]
        )
    table(
        rows,
        "pressure.csv",
        "drum_index page scene start_utc end_utc sp peak_center peak_sp pds_label records load_n tab_sha256",
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--cache", type=Path, default=HERE / ".raw" / "pressure")
    args = parser.parse_args()
    replay(args.cache, args.check)
