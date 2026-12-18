"""Predict a lower short-period reading ten days later on a separate set of nights."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256

import numpy as np
import raw
from clock_io import HERE, data, save
from obspy import read

raw.CACHE = HERE / ".raw" / "drop"
raw.CACHE.mkdir(parents=True, exist_ok=True)


def measure(pair):
    utc, offset = pair
    center = datetime.fromisoformat(utc) + timedelta(days=offset)
    file = raw.fetch(center)
    traces = read(str(file), format="MSEED") if file.stat().st_size else []
    _, original, clean = raw.fluctuations(traces, "S15")
    digest = sha256(file.read_bytes()).hexdigest()
    result = []
    for label, seq in (("all", original), ("clean", clean)):
        q = np.quantile(seq, [0.1, 0.5, 0.9]) if len(seq) >= 1080 else [""] * 3
        result.append([utc, offset, label, len(seq), *q, digest])
    return result


def compare(values):
    for kind in ("all", "clean"):
        for period, lo, hi in [
            ("early", "1971", "1972-04-22"),
            ("later", "1972-04-22", "1978"),
            ("all", "1971", "1978"),
        ]:
            x = {(r[0], r[1]): r[4:7] for r in values if r[2] == kind and r[4] != "" and lo <= r[0] < hi}
            ratios = np.array(
                [np.array(y) / x[utc, -5] for (utc, d), y in x.items() if d == 5 and (utc, -5) in x]
            )
            if not len(ratios):
                continue
            for metric, y in zip(["p10", "p50", "p90"], ratios.T, strict=True):
                yield [
                    kind,
                    period,
                    metric,
                    len(y),
                    int((y < 1).sum()),
                    *np.quantile(y, [0, 0.5, 1]),
                ]


def main():
    records = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        for result in pool.map(measure, [(r["utc"], d) for r in data for d in (-5, 5)]):
            records.extend(result)
    save("drop_native.csv", "utc offset kind blocks p10 p50 p90 sha256", records)
    save(
        "drop_scores.csv",
        "kind period metric n lower ratio_min ratio_median ratio_max",
        compare(records),
    )


if __name__ == "__main__":
    main()
