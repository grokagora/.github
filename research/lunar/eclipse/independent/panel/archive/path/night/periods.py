"""Compare two candidate periods using the same fitting interval."""

import csv
from datetime import datetime
from pathlib import Path

import numpy as np


def compare(site, rows):
    days = np.array([(datetime.fromisoformat(t) - datetime(1972, 1, 1)).days for t, _ in rows])
    y = np.array([v for _, v in rows])
    train = np.array(["1972-04-22" <= t < "1975" for t, _ in rows])
    test = np.array([t >= "1975" for t, _ in rows])
    for period in (346.62, 365.2422):
        theta = 2 * np.pi * days / period
        x = np.column_stack([np.ones(len(y)), np.cos(theta), np.sin(theta)])
        prediction = x @ np.linalg.lstsq(x[train], y[train], rcond=None)[0]
        scores = [np.corrcoef(prediction[m], y[m])[0, 1] for m in (train, test)]
        print(site, period, "train, later", *(round(float(r), 3) for r in scores))


if __name__ == "__main__":
    with Path(__file__).with_name("midnights.csv").open() as fp:
        compare(
            "native",
            [
                (r["utc"], np.log10(float(r["median_rms"])))
                for r in csv.DictReader(fp)
                if int(r["blocks"]) >= 1080
            ],
        )
    with Path(__file__).with_name("nights.csv").open() as fp:
        nights = list(csv.DictReader(fp))
    for site in ("14", "15", "16"):
        compare(site, [(r["median_date"], float(r["residual_dex"])) for r in nights if r["site"] == site])
