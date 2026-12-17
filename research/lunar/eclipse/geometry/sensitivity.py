# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Perturb a fixed terrain prediction without comparing it with any recordings."""

import csv
from collections import defaultdict

import numpy as np
import spiceypy as spice
from terrain import HERE, R, contacts, load, options, save, skyline, sun_position


def offsets(observer, profile, dates, stride=120):
    position = sun_position(observer)
    return np.array([contacts(t, position, profile, stride)[1] for t in dates])


def scenarios():
    yield "fine_grid", {"az_step": 0.005, "radial_step": 0.0075}
    yield "skip_500m", {"start": 0.51}
    yield "observer_plus_1m", {"observer_m": 1.0}
    yield "far_plus_4m", {"far_bias_m": 4.0}
    yield "far_minus_4m", {"far_bias_m": -4.0}
    for direction in ("north", "east"):
        for distance in (30, -30):
            yield f"{direction}_{distance}m", {direction + "_m": distance}


def run(args):
    sites, dates = load(args.geometry.resolve(), args.horizon)
    baseline = defaultdict(list)
    with (HERE / "terrain.csv").open() as source:
        for record in csv.DictReader(source):
            baseline[record["station"]].append(spice.str2et(record["first_light_utc"][:-1]))
    for name in sorted(dates):
        site = sites[name]
        times = dates[name]
        observer, profile = skyline(name, site, args.cache)
        original = offsets(observer, profile, times)
        if max(abs(original - baseline[name])) > 0.501:
            raise ValueError(f"{name} primary reconstruction failed")
        if min(profile[:, 2]) < 0.5:
            raise ValueError(f"{name} near field controls some azimuths")
        print(name, "ground minus LROC m", round((observer[2] - R) * 1000 - site[2], 3), flush=True)
        for scenario, kwargs in scenarios():
            changed, crest = skyline(name, site, args.cache, **kwargs)
            delta = offsets(changed, crest, times) - original
            print(
                name, scenario, np.round([min(delta), np.median(delta), max(delta)], 2), flush=True
            )
            yield (
                name,
                scenario,
                *(f"{v:.2f}" for v in (min(delta), np.median(delta), max(delta))),
            )


if __name__ == "__main__":
    args = options()
    save(
        "sensitivity.csv",
        ("station", "variant", "min_shift_s", "median_shift_s", "max_shift_s"),
        run(args),
        args.check,
    )
