"""Check whether changing the third least significant output bit can explain the yearly rise."""

from datetime import datetime
from hashlib import sha256

import numpy as np
from clock_io import HERE, day, rows, save
from obspy import read

METRICS = ("ordinary", "mod4", "parity")


def measure(row):
    t = datetime.fromisoformat(row["utc"])
    path = HERE / ".raw" / f"{t:%Y-%j}.mseed"
    if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError(f"{path.name} digest")
    traces = read(str(path), format="MSEED")
    parts = []
    for tr in traces:
        if (tr.stats.station, tr.stats.channel, tr.stats.sampling_rate) != ("S15", "SHZ", 53):
            raise ValueError(f"Unexpected data {tr.id}")
        parts.append(tr.data[: len(tr) // 530 * 530].reshape(-1, 530))
    data = np.vstack(parts).astype(np.int32)
    if data.min() < -1 or data.max() > 1023:
        raise ValueError(f"Unexpected code in {path.name}")
    valid = data != -1
    adjacent = valid[:, 1:] & valid[:, :-1]
    n = adjacent.sum(axis=1)
    take = n >= 390
    data, valid, adjacent, n = data[take], valid[take], adjacent[take], n[take]
    low = ((data & 4) == 0) & valid
    high = ((data & 4) != 0) & valid
    changes = np.diff(data) * adjacent
    folded = np.minimum(changes % 4, (-changes) % 4)

    # Force the four-count bit low and independently recompute from the two remaining bits.
    forced = np.where(valid, data & ~4, data)
    distance = np.abs(np.diff(forced & 3)) * adjacent
    if not np.array_equal(folded, np.minimum(distance, 4 - distance)):
        raise ValueError(f"Low bits changed in {path.name}")

    def rms(delta):
        return np.sqrt(np.sum(delta.astype(float) ** 2, axis=1) / n)

    original = rms(changes)
    varying = original > 0
    replay = round(np.median(original[varying]), 9)
    if varying.sum() != int(row["blocks"]) or replay != float(row["median_rms"]):
        raise ValueError(f"Midnight replay failed for {path.name}")
    counts = np.bincount(data[valid] % 8, minlength=8)
    medians = [np.median(rms(d)) for d in (changes, folded, changes % 2)]
    return [
        row["utc"],
        *medians,
        len(data),
        (~varying).sum(),
        n.sum(),
        (~high.any(axis=1)).sum(),
        (~low.any(axis=1)).sum(),
        *counts,
    ]


def compare(records):
    years = np.array([int(r[0][:4]) for r in records])
    t = np.array([day(r[0]) for r in records])
    x = np.cos((t - day("1972-02-01")) * 2 * np.pi / 365.2422)
    groups = {"all": years > 0, "earlier": years < 1975, "later": years >= 1975}
    groups.update({f"omit_{yr}": years != yr for yr in np.unique(years)})
    for name, take in groups.items():
        for i, metric in enumerate(METRICS, 1):
            y = np.log([r[i] for r in records])[take]
            slope = np.polyfit(x[take], y, 1)[0]
            yield [name, metric, len(y), 100 * np.expm1(2 * slope), np.corrcoef(x[take], y)[0, 1]]


def main():
    records = [measure(r) for r in rows("midnights.csv")]
    save(
        "bit_control.csv",
        "utc ordinary mod4 parity blocks flat valid_pairs bit_clear_only bit_set_only "
        "rem0 rem1 rem2 rem3 rem4 rem5 rem6 rem7",
        records,
    )
    save("bit_scores.csv", "sample metric nights feb_vs_aug_pct log_r", compare(records))


if __name__ == "__main__":
    main()
