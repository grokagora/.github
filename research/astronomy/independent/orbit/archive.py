"""Compare the MPC observations for the shortlist with independent predictions."""

import csv
from datetime import date
import gzip
import json
from pathlib import Path
import sys

from astropy.coordinates import solar_system_ephemeris
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import catalog
from nights import forecast
import trajectory


def angle(field):
    d, m, s = map(float, field.split())
    return d + m / 60 + s / 3600


def parse(lines):
    rows, offsets = [], []
    for line in lines:
        if len(line) != 80:
            raise ValueError("Malformed optical record")
        if line[14] == "s":
            if offsets[-1] is not None or line[32] != "1":
                raise ValueError("Unexpected spacecraft position")
            offsets[-1] = [float(line[i:i+11].replace(" ", "")) / 149597870.7 for i in [34, 46, 58]]
            continue
        if line[14] not in "ABCSX":
            raise ValueError("Unexpected optical record")
        year, month = map(int, line[15:22].split())
        t = (date(year, month, 1) - date(1858, 11, 17)).days + float(line[23:32]) - 1
        dec = angle(line[45:56]) * (-1 if line[44] == "-" else 1)
        rows.append((line[77:], t, angle(line[32:44]) * 15, dec, np.nan))
        offsets.append(None if line[14] == "S" else [0, 0, 0])
    return rows, np.array(offsets)


def main():
    mpc = json.loads(gzip.decompress((HERE / "mpc.json.gz").read_bytes()))
    if sorted(mpc["not_found"]) != ["DBT004 W84", "DBT010 W84"]:
        raise ValueError("WAMO result changed")
    solutions = {"C023": trajectory.solve("C023"), "C024": forecast.solution()}
    orbit = trajectory.load("orbit")
    for code, field in mpc["sites"].items():
        orbit.SITES[code] = (float(field[:9]), float(field[9:17]), float(field[17:])) if field.strip() else (0, 0, 0)
    sbdb = json.loads(gzip.decompress((HERE / "sbdb.json.gz").read_bytes()))
    control, = [dict(zip(sbdb["fields"], r, strict=True)) for r in sbdb["data"] if r[0] == "2010 WD81"]
    jd, kepler = catalog.elements([control])
    states = {"WD81": (jd[0], kepler(jd)[0], {56994})}
    for name, (fit_model, rows, fit) in solutions.items():
        states[name] = fit_model.EPOCH + 2400000.5, fit.x, {int(r[1]) for r in rows}
    pairs = [(r["target"], r["designation"]) for r in csv.DictReader((HERE / "catalog.csv").read_text().splitlines())]
    status, track = zip(*mpc["LA2749 G37"])
    if status != ("I", "I"):
        raise ValueError("Unexpected WAMO control status")
    mpc["obs"]["LA2749"] = track
    report = csv.writer(sys.stdout, lineterminator="\n")
    report.writerow(["target", "designation", "total", "outside_dates", "within_3arcsec",
                     "min_outside_arcsec", "nearest_mjd", "site"])
    with solar_system_ephemeris.set(str(catalog.RAW / "de440s.bsp")):
        for name, designation in [*pairs, ("C023", "LA2749")]:
            rows, offsets = parse(mpc["obs"][designation])
            epoch, state, training = states[name]
            sep = catalog.refine(orbit, epoch, state, rows, offsets)
            use = np.array([int(r[1]) not in training for r in rows])
            best = np.argmin(np.where(use, sep, np.inf))
            report.writerow([name, designation, len(rows), int(use.sum()), int((use & (sep <= 3)).sum()),
                             f"{sep[best]:.5f}", f"{rows[best][1]:.6f}", rows[best][0]])


if __name__ == "__main__":
    main()
