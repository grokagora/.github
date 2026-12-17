"""Read all three solar-cell channels for the 17 remaining local totalities."""

import argparse
import csv
from datetime import datetime

from shield_raw import HERE, SOLAR, TARGETS, build, save


def requests():
    with (HERE.parent / "moons.csv").open() as fp:
        times = {row["full_moon_ut"][:10]: datetime.fromisoformat(row["full_moon_ut"])
                 for row in csv.DictReader(fp)}
    with (HERE.parent / "geometry/contacts.csv").open() as fp:
        for row in csv.DictReader(fp):
            date = row["date"]
            site = int(row["station"][1:])
            if site not in (12, 14, 15) or (site == 14 and date in TARGETS):
                continue
            if row["deployed"] == "1" and row["full_in_utc"]:
                yield times[date], site, SOLAR


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("optical-raw.csv.gz", build("optical-tapes.csv", requests()), args.check)
