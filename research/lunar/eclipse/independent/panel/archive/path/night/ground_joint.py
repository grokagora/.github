"""Combine the catalog cuts with the same-night coil response on their intersection."""

import numpy as np
from clock_io import rows, save
from coil_score import scores


def main():
    step = {r["midnight"]: r for r in rows("coil_nights.csv") if r["sample"] == "main"}
    sample = []
    for r in rows("event_mask_nights.csv"):
        key = r["utc"]
        if r["padding_min"] != "30" or int(r["blocks"]) < 1080 or key not in step:
            continue
        c = step[key]
        sample.append(
            [key, int(c["pairs"]), float(r["feb_cos"]), np.log(float(r["mid"])), float(c["log_step"])]
        )
    records = [scores("all", sample, True, True)]
    for y in range(1971, 1978):
        records.append(scores(f"drop_{y}", [s for s in sample if not s[0].startswith(str(y))], True))
    records.append(scores("1975_on", [s for s in sample if s[0] >= "1975"], True, True))
    save(
        "ground_joint.csv",
        "sample year_means nights pairs ambient_pct coil_pct residual_pct ambient_lo ambient_hi coil_lo coil_hi residual_lo residual_hi",
        records,
    )


if __name__ == "__main__":
    main()
