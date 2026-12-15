"""Refit C024 after omitting one set of archival measurements at a time."""

import argparse
import csv
import importlib.util
import io
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("track", HERE.parent / "c024/track.py")
track = importlib.util.module_from_spec(spec)
spec.loader.exec_module(track)
orbit = track.orbit


def read(name):
    with (HERE.parent / name).open() as stream:
        return list(csv.DictReader(stream))


def measurements():
    release = track.training()
    assert len(release) == 12
    data = read("deep/centroids.csv")
    cfht = []
    for field in sorted({r["field"] for r in data}):
        rows = [[float(r[k]) for k in ("mjd_utc", "ra_deg", "dec_deg")]
                for r in data if r["field"] == field]
        cfht.append(("T09", *np.mean(rows, axis=0), 0.20))
    pair, = [r for r in read("c024/trials.csv") if r["east"] == r["north"] == "0"]
    late = [("W84", float(r["mjd_mid"]), float(pair[f"ra_{k}"]), float(pair[f"dec_{k}"]), 0.20)
            for k, r in zip("ab", read("c024/primary.csv"), strict=True)]
    assert len(cfht) == len(late) == 2 and pair["outcome"] == "pass"
    return release + cfht + late


def analyze():
    rows = measurements()
    group = np.repeat(["release", "early", "cfht", "late"], [9, 3, 2, 2])
    names = ["497114", "497124", "554309", "2014-07-27", "2016-02-02", "953779", "954075"]
    predict, _ = orbit.model(rows, planets=True)

    def evaluate(mask, alternate=False):
        train = [row for row, use in zip(rows, mask) if use]
        residual, sigma = orbit.model(train, planets=True)
        weights = [0.20, 0.10, 0.40] if alternate else [0.20]
        results = []
        for uncertainty in weights:
            errors = np.where(np.isin(group[mask], ["cfht", "late"]), uncertainty, sigma)
            fit = orbit.fit(residual, errors, np.ones(len(train), dtype=bool), track.prior.SEED)
            offsets = predict(fit.x)
            results.append((offsets, np.linalg.norm(offsets, axis=1)))
        return results

    original, = evaluate(group == "release")
    prior, = evaluate(np.isin(group, ["release", "early"]))
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(["omitted", "measurement", "mjd_mid_utc", "prior_n", "prior_as",
                    "east_as", "north_as", "radial_as", "sigma010_as", "sigma040_as"])
    for omit in ["early", "cfht", "late"]:
        baseline = original if omit == "early" else prior
        nominal, tight, loose = evaluate(group != omit, alternate=True)
        for i in np.flatnonzero(group == omit):
            values = [baseline[1][i], *nominal[0][i], nominal[1][i], tight[1][i], loose[1][i]]
            table.writerow([omit, names[i - 9], f"{rows[i][1]:.9f}", 9 if omit == "early" else 12,
                            *[f"{v:.4f}" for v in values]])
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = analyze()
    if args.check:
        with (HERE / "residuals.csv").open() as stream:
            saved = list(csv.reader(stream))
        actual = list(csv.reader(io.StringIO(result)))
        assert saved[0] == actual[0]
        for old, new in zip(saved[1:], actual[1:], strict=True):
            assert old[:4] == new[:4]
            tolerances = [0.05, 0.001, 0.001, 0.001, 0.001, 0.001]
            for a, b, tol in zip(old[4:], new[4:], tolerances, strict=True):
                if abs(float(a) - float(b)) > tol:
                    raise SystemExit(f"{old[1]} residual changed")
    print(result, end="")
