"""Compare the timing of the drop in seismic counts and cable temperature."""

from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

import numpy as np
from clock_io import save
from obspy import UTCDateTime, read
from raw import fluctuations
from thermal_history import data, day, rows

OFFSETS = (-5, 0, 5)
NIGHTS = {r["utc"]: r["sha256"] for r in rows("midnights.csv") if r["utc"] < "1975"}
ENDPOINTS = {
    (r["utc"], int(r["offset"])): r["sha256"] for r in rows("drop_native.csv") if r["kind"] == "all"
}


def motion(utc, offset):
    center = datetime.fromisoformat(utc) + timedelta(days=offset)
    root = Path(".raw/drop" if offset else ".raw")
    file = root / f"{center:%Y-%j}.mseed"
    digest = ENDPOINTS[utc, offset] if offset else NIGHTS[utc]
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Hash mismatch for {file}")
    if not file.stat().st_size:
        return np.nan, np.nan
    s = read(str(file), format="MSEED")
    c = UTCDateTime(center)
    hour = s.slice(c - 1800, c + 1800, nearest_sample=False)
    results = []
    for stream, need in [(hour, 180), (s, 1080)]:
        _, v, _ = fluctuations(stream, "S15")
        results.append(np.median(v) if len(v) >= need else np.nan)
    return results


def cable(probe):
    t, y, _ = data(probe)

    def median(center):
        k = (t >= center - 0.125) & (t < center + 0.125)
        if k.sum() < 3 or np.ptp(t[k]) < 0.125:
            return np.nan
        return np.median(y[k])

    return np.array([[median(day(d) + i) for i in OFFSETS] for d in NIGHTS])


def share(x):
    return (x[:, 0] - x[:, 1]) / (x[:, 0] - x[:, 2])


def main():
    scores = np.array([[motion(d, i) for i in OFFSETS] for d in NIGHTS])
    details, summary = [], []
    for p in (1, 2):
        label = f"TC{p}1"
        temp = cable(p)
        tc = share(temp)
        for h, rms in zip((1, 6), scores.transpose(2, 0, 1), strict=True):
            raw, log = share(rms), share(np.log(rms))
            ok = np.isfinite(tc + log)
            for i, utc in enumerate(NIGHTS):
                details.append([label, h, utc, int(ok[i]), *temp[i], *rms[i], tc[i], raw[i], log[i]])
            for scale, value in [("ln_rms", log), ("rms", raw), ("rms_squared", share(rms**2))]:
                a, b = tc[ok], value[ok]
                summary.append(
                    [
                        label,
                        h,
                        scale,
                        len(a),
                        np.median(a),
                        np.median(b),
                        np.median(a - b),
                        (a > b).sum(),
                        ((b < 0) | (b > 1)).sum(),
                    ]
                )
    save(
        "cooling_pairs.csv",
        "cable hours utc matched k_m5 k_0 k_p5 rms_m5 rms_0 rms_p5 tc_share rms_share log_share",
        details,
    )
    save(
        "cooling_share.csv",
        "cable hours scale n median_tc median_score median_delta tc_ahead nonmonotone_score",
        summary,
    )


if __name__ == "__main__":
    main()
