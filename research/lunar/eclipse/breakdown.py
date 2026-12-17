"""Explain the strongest daily scores and all labeled eclipses, without rescoring days."""

import argparse
import csv
import gzip
import io
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent


def explain():
    data = {}
    with gzip.open(HERE / "halfhours.csv.gz", "rt") as fp:
        for record in csv.DictReader(fp):
            raw = record["search"]
            data[record["utc"], record["station"]] = (
                int(record["blocks"]),
                float(raw) if raw else None,
            )
    with (HERE / "background.csv").open() as fp:
        ranked = [r for r in csv.DictReader(fp) if int(r["rank"]) <= 10 or r["eclipse"]]
    for r in ranked:
        start = datetime.fromisoformat(r["peak"]) - timedelta(hours=6)
        slots = [
            (start + timedelta(minutes=30 * i)).isoformat(timespec="minutes")
            for i in range(24)
        ]
        scores = []
        for site in ("14", "15", "16"):
            counts, values = zip(*(data[k, site] for k in slots))
            central = sum(counts[6:18])
            outer = sum(counts) - central
            a = [values[k] for k in (7, 8, 9, 14, 15, 16) if values[k] is not None]
            b = [x for x in values[:6] + values[18:] if x is not None]
            hi = median(a) if a else None
            lo = median(b) if b else None
            score = ""
            if min(central, outer) >= 1080:
                value = (hi - lo) / (hi + lo + 1e-8) if a and b else 0
                scores.append(value)
                score = f"{value:.8f}"
            yield r["rank"], r["peak"], site, central, outer, hi, lo, score
        if f"{median(scores):.8f}" != r["score"]:
            raise ValueError(f"Check peak {r['peak']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(
        (
            "rank",
            "peak",
            "station",
            "central_blocks",
            "outer_blocks",
            "shoulder",
            "baseline",
            "score",
        )
    )
    writer.writerows(explain())
    path = HERE / "breakdown.csv"
    if args.check:
        if path.read_text() != buf.getvalue():
            raise ValueError("Check breakdown.csv")
    else:
        path.write_text(buf.getvalue())
