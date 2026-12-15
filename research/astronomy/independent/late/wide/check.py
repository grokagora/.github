"""Recompute the ESA decisions offline from the saved exposures and comparison table."""

import csv
from hashlib import sha256
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / f"{name}.csv").open() as stream:
        return list(csv.DictReader(stream))


def evaluate(date, rows):
    assert len(rows) == 289
    assert {(int(r["east"]), int(r["north"])) for r in rows} == set(product(range(-96, 97, 12), repeat=2))
    controls, survivors = [], []
    center, = [r for r in rows if r["east"] == r["north"] == "0"]
    for row in rows:
        if float(row["coverage"]) < 0.9:
            assert row["flag"] == "missing" and row["usable"] == row["passed"] == "0"
            continue
        scores = [float(row[f"s{i}"]) for i in range(1, 5)]
        assert abs(sum(scores) / 2 - float(row["score"])) < 0.00016
        bright = float(row["score"]) >= 6 and sum(s >= 3 for s in scores) >= 2
        veto = max(float(row[band]) for band in "riz") >= 5
        usable = int(row["ref_bands"]) >= 2
        assert bright == (row["flag"] == "bright")
        assert veto == bool(int(row["veto"])) and usable == bool(int(row["usable"]))
        assert bool(int(row["passed"])) == (bright and usable and not veto)
        if row is not center and usable:
            controls.append(row)
            if bright and not veto:
                survivors.append(row)
    summary, = [r for r in read("decisions") if r["date"] == date]
    assert len(controls) == int(summary["usable"]) and len(survivors) == int(summary["passed"])
    if date == "2022-10-22":
        assert not controls and center["flag"] == "missing" and summary["result"] == "inconclusive"
    else:
        assert center["score"] == summary["score"] == "2.2975" and center["veto"] == "0"
        assert center["flag"] == summary["result"] == "weak" and center["ref_bands"] == "3"
        assert (len(controls), len(survivors)) == (152, 8)
    print(date, summary["result"], len(controls), "usable controls,", len(survivors), "passed")


def main():
    hashes = {
        "protocol.md": "88dabe1b9c9d34d4dfb7bc885b6c2b48226d968d033755fe3f13f05302d83f93",
        "predictions.csv": "fe0b79a787d22f03fa35aaaeb9f3dd11be81bf54d9e3b380b3a104c5a0eed11f",
    }
    for name, digest in hashes.items():
        assert sha256((HERE / name).read_bytes()).hexdigest() == digest
    images = read("predictions")
    assert len(images) == 8
    for p, r in zip(images, read("registration"), strict=True):
        assert p["image"] == r["image"]
        assert int(r["stars"]) >= 12 and float(r["median_as"]) <= 0.6
        assert (float(r["edge_px"]) < 0) == p["image"].startswith("J04")
    plates = read("plate")
    assert len(plates) == 4
    for row in plates:
        assert max(float(row[k]) for k in ("affine_y", "quadratic_y")) < -430
        assert int(row["matches"]) >= 330 and max(int(row[k]) for k in ("minus30px", "plus30px")) <= 2
    compared = read("compared")
    for trial, row in zip(read("trials"), compared, strict=True):
        assert all(row[k] == v for k, v in trial.items())
    for date in sorted({p["utc_mid"][:10] for p in images}):
        evaluate(date, [row for row in compared if row["date"] == date])


if __name__ == "__main__":
    main()
