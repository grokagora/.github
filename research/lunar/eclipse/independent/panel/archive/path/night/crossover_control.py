"""Refit the crossover forecasts after exclusions in crossover-control.md."""

from datetime import datetime
from hashlib import sha256

import numpy as np
from clock_io import HERE, day, rows, save, utc
from crossover import OFFSETS, compare, observations
from receipts import DIGESTS

MOTORS = {6, 7, 8}
HEATER = {12}


def receipts():
    events = set()
    for name, digest in DIGESTS.items():
        path = HERE / ".raw" / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} digest")
        for r in rows(path):
            if r["MAP"] != "1" or r["date_error"] != "-" or r["data_error"] != "-":
                continue
            code = int(r["command"])
            if code in MOTORS | HEATER:
                events.add((datetime.fromisoformat(r["date"].removesuffix("Z")), code))
    reference = {
        (datetime.fromisoformat(r["receipt_utc"]), int(r["octal"], 8) - 0o62)
        for r in rows("leveling.csv")
    }
    reference.update(
        (datetime.fromisoformat(r["command_utc"]), 12) for r in rows("heater15_commands.csv")
    )
    if reference - events:
        raise ValueError(f"Unmatched tape receipts: {sorted(reference - events)}")
    return sorted(events)


def distances(events, codes, t):
    times = np.array([day(d.isoformat()) for d, code in events if code in codes])
    i = times.searchsorted(t)
    earlier = np.where(i > 0, times[i - 1], -np.inf)
    later = np.where(i < len(times), times[np.minimum(i, len(times) - 1)], np.inf)
    return 24 * np.minimum(t - earlier, later - t)


def controls(t, y):
    events = receipts()
    motor = distances(events, MOTORS, t)
    heater = distances(events, HEATER, t)
    nearest = np.minimum(motor, heater)
    by_hour = {
        (r["midnight"], float(r["offset"])): r
        for r in rows("dial.csv") + rows("minute.csv")
        if r["method"] == "hour"
    }
    noisy = np.zeros_like(y, dtype=bool)
    audit = []
    for i, j, k in zip(*np.where(np.isfinite(y)), strict=True):
        offset = (-1, 1)[j] * OFFSETS[k]
        r = by_hour[utc[i], offset]
        clean, n = int(r["clean_blocks"]), int(r["blocks"])
        noisy[i, j, k] = 10 * clean < 9 * n
        audit.append(
            [
                utc[i],
                offset,
                r["center"],
                motor[i, j, k],
                heater[i, j, k],
                n,
                clean,
                int(noisy[i, j, k]),
            ]
        )
    save(
        "crossover_control_hours.csv",
        "midnight offset center motor_distance_h thermal_distance_h blocks clean_blocks noisy",
        audit,
    )
    return {
        "baseline": np.zeros_like(noisy),
        "both12": nearest <= 12,
        "both24": nearest <= 24,
        "motor24": motor <= 24,
        "thermal24": heater <= 24,
        "clean90": noisy,
        "both24_clean90": (nearest <= 24) | noisy,
    }


def main():
    t, y = observations()
    results = []
    for mask, drop in controls(t, y).items():
        screened = np.where(drop, np.nan, y)
        use = np.isfinite(screened).sum(axis=2).min(axis=1) >= 4
        train = use & (utc < "1975")
        test = use & (utc >= "1975")
        removed = np.count_nonzero(drop & np.isfinite(y))
        for mode, data in [("screened", screened), ("same_nights", y)]:
            if mode == "same_nights" and mask == "baseline":
                continue
            if not np.isfinite(data[train]).any(axis=0).all() or not test.any():
                raise ValueError(f"Insufficient support for {mask}")
            scores, _, _ = compare(t, data, train, test, mask)
            for name, side, model, n, m, hours, error, nightly in scores:
                results.append([name, mode, side, model, removed, n, m, hours, error, nightly])
    save(
        "crossover_control.csv",
        "mask mode target model flagged_hours train test test_hours log_rmse nightly_log_rmse",
        results,
    )


if __name__ == "__main__":
    main()
