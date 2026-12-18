"""Refit band ratios after dropping the loudest ten-second blocks within each hour."""

from datetime import datetime
from hashlib import sha256

import numpy as np
from between_read import regular_blocks
from between_score import eligible, frequency, read_tables
from clock_io import rows, save
from clock_reading import hour
from obspy import UTCDateTime, read
from spectrum import AWAY, BAND, HZ, spectrum

CUTS = (100, 90, 50, 25)


def power(row):
    center = datetime.fromisoformat(row["center"])
    path = hour(center)
    if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError(f"{path.name} digest")
    t = UTCDateTime(center)
    clip = read(str(path), format="MSEED").slice(t - 1800, t + 1800, nearest_sample=False)
    d, mask = (np.vstack(v) for v in zip(*regular_blocks(clip), strict=True))
    if len(d) != int(row["regular"]):
        raise ValueError(row["center"])
    order = np.argsort((d**2).sum(1) / mask.sum(1), kind="stable")
    for percent in CUTS:
        chosen = order[: len(order) * percent // 100]
        p = spectrum(d[chosen], mask[chosen])
        high = HZ >= 10
        result = [p[k].sum() for k in (BAND, high, BAND & AWAY, high & AWAY)]
        if min(result) <= 0:
            raise ValueError("Nonpositive power")
        yield percent, len(chosen), result


def main():
    t, _, data = read_tables()
    keep = np.isfinite(data["mid"])
    use, _ = eligible(keep, 2)
    values = {
        cut: {key: np.full_like(t, np.nan) for key in ("mid", "high", "mid_away", "high_away")}
        for cut in CUTS
    }
    table = rows("between_hours.csv")
    readings, fits = [], []
    for i, j in zip(*np.where(keep & use[:, None]), strict=True):
        row = table[i * t.shape[1] + j]
        for cut, count, powers in power(row):
            readings.append([row["midnight"], row["hours"], cut, count, *powers])
            for k, v in zip(values[cut], powers, strict=True):
                values[cut][k][i, j] = v
                if cut == 100 and not np.isclose(v, data[k][i, j], rtol=0, atol=6e-9):
                    raise ValueError("Full power check failed")
    for cut in CUTS:
        fits.extend(frequency(str(cut), keep, 2, t, values[cut]))
    save(
        "between_quiet_hours.csv", "midnight hours kept_pct blocks mid high mid_away high_away", readings
    )
    save("between_quiet.csv", "kept_pct screen metric nights hours feb_pct", fits)


if __name__ == "__main__":
    main()
