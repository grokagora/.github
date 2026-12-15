"""Supply the five reference days at S12."""
import argparse
import csv
import hashlib

from sources import CACHE, HERE, acquire


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    manifest = HERE / "vertical.sha256"
    files = []
    CACHE.mkdir(exist_ok=True)
    with (HERE / "predictions.csv").open() as source:
        for row in csv.DictReader(source):
            if row["eligible"] != "1" or row["event"].startswith("1976-156"):
                continue
            p = acquire.fetch("followup", row["event"][:8])
            files.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n")
    if args.collect:
        manifest.write_text("".join(files))
    elif manifest.read_text() != "".join(files):
        raise ValueError("Vertical records differ from manifest")


if __name__ == "__main__":
    main()
