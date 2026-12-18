"""Remove narrow sinusoids from the Apollo 16 anomaly and the Apollo 15 annual series."""

import argparse
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from readout import compare, products
from receivers import HERE, read, save
from spectrum import blocks

BANDS = {
    "full": (),
    "bin56": (56,),
    "bins55_57": range(55, 58),
    "bins53_59": range(53, 60),
    "bins43_49": range(43, 50),
    "bins63_69": range(63, 70),
}


def measure(root, site, weights):
    rows = read(root / ("midnights.csv" if site == "S15" else "transfer.csv"))
    for row in rows:
        if site == "S16" and (row["station"] != site or row["utc"] < "1977-08"):
            continue
        date = datetime.fromisoformat(row["utc"]) + timedelta(days=int(row.get("offset_d", 0)))
        prefix = "" if site == "S15" else "S16-"
        d, valid = blocks(root / ".raw" / f"{prefix}{date:%Y-%j}.mseed", row, site)
        keep = abs(d).max(axis=1) <= 8
        d, valid = d[keep, :512], valid[keep, :512]
        masks, ids = np.unique(valid[:, :32], axis=0, return_inverse=True)
        out = [date.isoformat(), len(d)]
        for bins in BANDS.values():
            z = d.copy()
            if bins:
                phases = np.arange(512)[:, None] * np.array(bins) * 2 * np.pi / 512
                design = np.column_stack([np.sin(phases), np.cos(phases)])
                for i, mask in enumerate(np.tile(masks, (1, 16))):
                    loc = np.ix_(ids == i, mask)
                    basis = np.linalg.qr(design[mask])[0]
                    z[loc] -= z[loc] @ basis @ basis.T
            out.append(round(np.median(products(z, valid)[:, 2:] @ weights), 9))
        yield out


def main(root, check):
    weights = np.array(
        [
            float(r["weight"])
            for r in read(root / "readout_lags.csv")
            if r["weight"] and r["limit"] == "8" and r["period"] == "before"
        ]
    )
    header = ["utc", "blocks", *BANDS]
    save("cold_band.csv", header, measure(root, "S16", weights), check)
    data = list(measure(root, "S15", weights))
    ref = [r for r in read(root / "readout.csv") if r["limit"] == "8"]
    for row, original in zip(data, ref, strict=True):
        if row[:2] != [original["utc"], int(original["blocks"])] or not np.isclose(
            row[2], float(original["lag"]), atol=1e-8
        ):
            raise ValueError(f"Original lag estimate changed for {row[0]}")
    save("cold_hadley.csv", header, data, check)
    x = np.array([float(r["feb"]) for r in ref])
    y = np.array([r[2:] for r in data])
    scores = []
    for period, take in [("before", slice(42)), ("later", slice(42, None)), ("all", slice(None))]:
        slopes, r = compare(x[take], y[take])
        for name, effect, corr in zip(BANDS, slopes, r, strict=True):
            scores.append([period, name, len(x[take]), effect, corr])
    save("cold_hadley_fit.csv", ["period", "removed", "n", "change", "r"], scores, check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    main(args.root, args.check)
