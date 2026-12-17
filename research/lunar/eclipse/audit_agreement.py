"""Audit eclipse exposure, training overlap and measured costs from the released tables."""

import csv
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
EARLY = "1972-04-22"
SPLIT = "1974-01-01"
END = "1977-10-01"


def read(name):
    with (HERE / f"{name}.csv").open() as fp:
        return list(csv.DictReader(fp))


def overlap(rows):
    centers = [
        datetime.fromisoformat(r["full_moon_ut"])
        for r in read("moons")
        if EARLY <= r["full_moon_ut"] < SPLIT
    ]
    days = set()
    for t in centers:
        days.add((t - timedelta(hours=6)).date())
        days.add((t + timedelta(hours=6) - timedelta(seconds=1)).date())
    separate = [r for r in rows if datetime.fromisoformat(r["day"]).date() not in days]
    independent = [
        r
        for r in rows
        if all(
            abs(datetime.fromisoformat(r["peak"]) - t) >= timedelta(hours=12)
            for t in centers
        )
    ]
    print(
        "Training clips, touched dates, eligible dates outside, nonoverlapping peak windows",
        len(centers),
        len(days),
        len(separate),
        len(independent),
    )
    print(
        "Highest nonoverlapping peak", independent[0]["peak"], independent[0]["score"]
    )


def eclipses():
    sites = {"S14", "S15", "S16"}
    full = {}
    for r in read("geometry/contacts"):
        if EARLY <= r["date"] < END and r["station"] in sites and r["full_in_utc"]:
            full.setdefault(r["date"], set()).add(r["station"])
    targets = {day for day, selected in full.items() if selected == sites}
    selected = {
        r["day"] for r in read("agreement") if r["rank"] and int(r["rank"]) <= 4
    }
    if targets != selected:
        raise ValueError("Check geometry against the four highest scores")
    for r in read("moons"):
        if r["maximum"][:10] not in targets:
            continue
        t = datetime.fromisoformat(r["maximum"])
        row = next(r for r in read("agreement") if r["day"] == str(t.date()))
        print(
            row["day"],
            "peak minus maximum in seconds",
            (datetime.fromisoformat(row["peak"]) - t).total_seconds(),
        )


def timing(row, early):
    name = "staged_early" if early else "staged_late"
    trials = read(name)
    manifest = HERE / ("earlier.sha256" if early else "continuous.sha256")
    if [r["source"] for r in trials] != [
        line.split()[1] for line in manifest.read_text().splitlines()
    ]:
        raise ValueError(f"{name} and {manifest.name} differ")

    def total(column):
        return sum(int(r[column]) for r in trials)

    for key in ("centers", "hits", "full", "S14", "S15", "S16"):
        if total("full_bins" if key == "full" else key) != int(row[key]):
            raise ValueError(f"Check {key} in {name}")
    common, full, staged = (total(k) / 1e9 for k in ("shared", "full", "staged"))
    print(name, "seconds shared, full, staged", common, full, staged)
    print(
        "Reduction in bins, search time, combined time (%)",
        100 * (1 - int(row["staged"]) / int(row["full"])),
        100 * (full - staged) / full,
        100 * (full - staged) / (common + full),
    )


if __name__ == "__main__":
    eclipses()
    rows = sorted(
        (r for r in read("background_early") if r["rank"]), key=lambda r: int(r["rank"])
    )
    print(
        "Earlier eligible dates and alerts",
        len(rows),
        sum(float(r["score"]) >= 0.18 for r in rows),
    )
    for row in rows:
        if int(row["rank"]) <= 5 or row["day"] == "1972-07-26":
            print(row["peak"], row["rank"], row["score"])
    overlap(rows)
    for row in read("band_cost"):
        timing(row, row["start"] == EARLY)
