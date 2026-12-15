"""Cross-check selected times against the Apollo expanded and short-period catalogs."""

import argparse
import csv
import hashlib
import io
from datetime import datetime, timedelta

from fetch import CACHE, ROOT, download

ZENODO = "https://zenodo.org/records/8373651/files/"
DIGESTS = {
    "14": "160018f23ce9338ce77c9c3707e85da27dce8456ea2ffc0c98e1b4816570d1a9",
    "15": "b960fb4e1f2e673f2ab1b75c5a6c423b038bc459c4148c302b1bce3c2b874dae",
    "16": "bb7dda58fd0655fc5446b7cf16d1c2f4a67c61f63f285408238f4647a27ab0ce",
}


def catalogs():
    with (ROOT.parent / "events.csv").open() as source:
        expanded = []
        for row in csv.DictReader(source):
            start = datetime.strptime(row["event"], "%Y-%j-%H%M")
            expanded.append((start, start, row["event"], row["updated"] + row["cluster"]))
    yield "PDS", expanded
    CACHE.mkdir(exist_ok=True)
    for station, digest in DIGESTS.items():
        path = CACHE / f"sp{station}.csv"
        raw = path.read_bytes() if path.exists() else download(ZENODO + f"S{station}_New_MQ_SP.csv")
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"Short-period catalog differs at S{station}")
        if not path.exists():
            path.write_bytes(raw)
        dates, by_day = [], []
        for row in csv.DictReader(io.StringIO(raw.decode("ascii"))):
            if row["Start"] == "NaT":
                continue
            start, end = [datetime.strptime(row[k], "%d/%m/%Y %H:%M") for k in ("Start", "End")]
            dates.append((start, end, row["ID"], row["Type"]))
            # On S15 the calendar date and day of year frequently disagree.
            base = datetime(int(row["YYYY"]), 1, 1)
            alternate = base + timedelta(days=int(row["DOY"]) - 1, hours=start.hour,
                                         minutes=start.minute)
            by_day.append((alternate, alternate + (end - start), row["ID"], row["Type"]))
        yield f"S{station}", dates
        if by_day != dates:
            yield f"S{station}_DOY", by_day


def leads():
    with (ROOT / "audit.csv").open() as source:
        yield from sorted({(r["day"], r["anchor_s"]) for r in csv.DictReader(source)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(("day", "anchor_s", "source", "id", "type", "nearest_start", "offset_s",
                     "overlap_120_1140_s"))
    records = list(catalogs())
    for day, anchor in leads():
        t = datetime.strptime(day, "%Y-%j") + timedelta(seconds=float(anchor))
        for source, rows in records:
            hit = min(rows, key=lambda x: abs(x[0] - t))
            start, _, key, label = hit
            overlap = sum(a <= t + timedelta(seconds=1140) and b >= t + timedelta(seconds=120)
                          for a, b, _, _ in rows)
            writer.writerow((day, anchor, source, key, label, start.strftime("%Y-%j-%H%M"),
                             f"{(start - t).total_seconds():.3f}", overlap))
    path = ROOT / "crosscheck.csv"
    if args.check:
        if path.read_text() != buf.getvalue():
            raise ValueError("Catalog matches differ")
    else:
        path.write_text(buf.getvalue())


if __name__ == "__main__":
    main()
