"""Remove the nights most favorable to the annual forecast without refitting it."""

import numpy as np
from clock_io import rows, save


def influence():
    records = rows("crossover_nights.csv")
    dates = sorted({r["utc"] for r in records})
    losses = {}
    for model in ("annual", "flat", "lunar12", "sidereal"):
        data = [r for r in records if r["model"] == model]
        if [r["utc"] for r in data] != dates:
            raise ValueError(f"Unpaired forecast dates for {model}")
        mse = np.array([[float(r["mse_early"]), float(r["mse_late"])] for r in data])
        losses[model] = np.column_stack((mse, mse.mean(axis=1)))

    for model in ("flat", "lunar12", "sidereal"):
        for i, side in enumerate(("early", "late", "pooled")):
            base = losses[model][:, i]
            year = losses["annual"][:, i]
            delta = base - year
            order = np.argsort(-delta)
            for count in (0, 1, 2, 3, 5):
                left = order[count:]
                yield [
                    model,
                    side,
                    count,
                    " ".join(dates[j][:10] for j in order[:count]),
                    (delta[left] > 0).sum(),
                    np.sqrt(year[left].mean()),
                    np.sqrt(base[left].mean()),
                    1 - year[left].mean() / base[left].mean(),
                ]


if __name__ == "__main__":
    save(
        "crossover_influence.csv",
        "alternative target removed dates wins annual_rmse other_rmse mse_skill",
        influence(),
    )
