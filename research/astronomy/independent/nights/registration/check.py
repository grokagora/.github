"""Summarize saved astrometry and project its residuals on the forecast minor axis."""

import csv
from math import hypot
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def summary(rows):
    selected = [r for r in rows if r["flag"] == "measured"]
    nights = {r["utc_mid"][:10] for r in selected}
    print(len(selected), "of", len(rows), "exposures on", len(nights), "dates")
    for key in ["header_as", "radial_as", "prior_as"]:
        print(key, f"{median(float(r[key]) for r in selected):.4f}")


def main():
    rows = read(HERE / "astrometry.csv")
    predictions = read(HERE.parent / "predictions.csv")
    assert len(rows) == len(predictions) == 27
    for later in (False, True):
        sample = [r for r in rows if (r["utc_mid"][:4] > "2018") == later]
        print("After 2020" if later else "2018")
        summary(sample)
    print("Exposure, cross-axis residual, estimated scale, ratio")
    for r, p in zip(rows, predictions, strict=True):
        assert r["expnum"] == p["expnum"] and r["utc_mid"] == p["utc_mid"]
        assert int(r["stars"]) >= 8 and float(r["loo_med_as"]) <= 0.35
        assert abs(hypot(float(r["east_as"]), float(r["north_as"])) - float(r["radial_as"])) < 0.00015
        if r["flag"] != "measured":
            continue
        assert float(r["peak"]) >= 5 and float(r["radial_as"]) <= 1
        east, north = -float(p["axis_north"]), float(p["axis_east"])
        cross = east * float(r["east_as"]) + north * float(r["north_as"])
        scale = hypot(float(p["minor_arcsec"]), east * float(r["err_e_as"]), north * float(r["err_n_as"]))
        print(r["expnum"], f"{cross:+.3f} {scale:.3f} {cross / scale:+.2f}")


if __name__ == "__main__":
    main()
