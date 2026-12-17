# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Predict unseen partial eclipses with two published-data position fits."""

import argparse
import csv
from datetime import datetime

from edges import HERE, entrance, kernels
from eclipse import event
from shield_raw import SOLAR, build, save

CASES = {
    "1970-02-21": ("12",),
    "1970-08-17": ("12",),
    "1972-07-26": ("15",),
    "1973-01-18": ("12", "14", "15"),
    "1973-06-15": ("15",),
    "1973-12-10": ("12", "14", "15"),
}
BIAS = -105.70369321105136


def cases():
    with (HERE.parents[1] / "moons.csv").open() as fp:
        times = {r["full_moon_ut"][:10]: datetime.fromisoformat(r["full_moon_ut"])
                 for r in csv.DictReader(fp)}
    times.update({"1970-02-21": datetime(1970, 2, 21, 8, 19), "1970-08-17": datetime(1970, 8, 17, 3, 15)})
    for d, sites in CASES.items():
        for s in sites:
            yield d, s, times[d]


def predict():
    kernels()
    with (HERE / "edges.csv").open() as fp:
        coords = {(r["site"], r["method"]): (float(r["latitude"]), float(r["east_longitude"]))
                  for r in csv.DictReader(fp) if len(r["dates"].split()) == 5}
    with (HERE.parents[1] / "geometry/contacts.csv").open() as fp:
        contacts = {(r["date"], r["station"][1:]): r for r in csv.DictReader(fp)}
    yield ["date", "site", "coverage", "peak_utc", "half_in_utc", "center_pred_s", "entrance_pred_s"]
    for d, s, moon in cases():
        if (d, s) in contacts:
            row = contacts[d, s]
            coverage, peak, edge = row["peak_fraction"], row["peak_utc"], row["half_in_utc"]
        else:
            detail, _ = event(d, moon, "N", "S"+s)
            coverage, peak, edge = detail[8], detail[7], detail[5]
        forecasts = []
        for method in ("center", "entrance"):
            if not edge or s == "14":
                forecasts.append("")
                continue
            try:
                forecasts.append(round(entrance(d, *coords[s, method]) + BIAS, 2))
            except ValueError as exc:
                if "different signs" not in str(exc):
                    raise
                forecasts.append("no crossing")
        yield [d, s, coverage, peak, edge, *forecasts]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if args.fetch:
        requests = ((moon, int(s), SOLAR) for d, s, moon in cases())
        save(HERE / "partial.csv.gz", build(HERE / "tapes.csv", requests), False)
    else:
        with (HERE / "predictions.csv").open("w") as fp:
            csv.writer(fp, lineterminator="\n").writerows(predict())
