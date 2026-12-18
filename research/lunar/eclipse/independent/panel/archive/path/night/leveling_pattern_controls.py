"""Look for four-pulse recurrence in archived Z-command comparisons."""

from datetime import datetime
from hashlib import sha256

import numpy as np
from clock_io import rows, save
from leveling_controls import CACHE
from leveling_pattern import slopes
from obspy import UTCDateTime, read
from scipy.signal import find_peaks


def controls():
    for row in rows("leveling_controls.csv"):
        t = datetime.fromisoformat(row["z"])
        path = CACHE / f"{t:%Y-%j-%H%M%S-%f}.mseed"
        if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(path.name)
        if not path.stat().st_size:
            continue
        stream = read(str(path), format="MSEED")
        for side, offset in [("before", -33), ("after", 3)]:
            if not row[f"{side}_peak"]:
                continue
            start = UTCDateTime(t) + offset
            (tr,) = stream.slice(start, start + 30, nearest_sample=False)
            d = slopes(tr.data)
            idx = find_peaks(abs(d), height=10, distance=36)[0]
            signs = np.sign(d[idx])
            pattern = "".join("+" if v > 0 else "-" for v in signs[:4])
            miss = [np.sum(signs[k:] != signs[:-k]) if len(signs) > k else "" for k in range(1, 5)]
            yield [row["z"], side, row[f"{side}_peak"], len(signs), pattern, *miss]


if __name__ == "__main__":
    save(
        "leveling_pattern_controls.csv",
        "utc side peak pulses signs misses1 misses2 misses3 misses4",
        controls(),
    )
