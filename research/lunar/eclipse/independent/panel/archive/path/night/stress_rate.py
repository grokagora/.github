"""Compare thermal candidate rates with quiet spectra at the same lunar midnight."""

import csv
import subprocess
from datetime import datetime, timedelta
from hashlib import sha256

import numpy as np
from clock_io import HERE, rows, save
from event_mask import EPOCH, catalog

DAY = timedelta(days=1)
URL = (
    "https://service.earthscope.org/mustang/measurements/1/query?metric=percent_availability"
    "&net=XA&sta=S15&cha=SHZ&start=1971-07-30&end=1977-10-01&format=text"
)
DIGEST = "90e60ecf1aa9d51ffb568850771445e866f2ad97a3cfa37ba000973dcde2c6f0"


def availability():
    path = HERE / ".raw" / "stress-availability.txt"
    if not path.exists():
        data = subprocess.check_output(["curl", "-fsSL", "--retry", "3", "--max-time", "60", URL])
        if sha256(data).hexdigest() != DIGEST:
            raise ValueError("Check updated EarthScope availability record")
        path.write_bytes(data)
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected availability data")
    with path.open() as f:
        next(f)
        return {
            datetime.strptime(r["start"], "%Y/%m/%d %H:%M:%S"): float(r["value"]) / 100
            for r in csv.DictReader(f)
            if r["target"] == "XA.S15..SHZ.M"
        }


def exposure(start, stop, coverage):
    days = 0
    while start < stop:
        date = start.replace(hour=0, minute=0, second=0)
        end = min(stop, date + DAY)
        days += coverage.get(date, 0) * (end - start) / DAY
        start = end
    return days


def counts():
    coverage = availability()
    windows = [
        (a + (b - a) / 2, 0 if k == 5 else 1 if k in (1, 2) else 2)
        for a, b, k in catalog(HERE / ".raw" / "S15_New_MQ_SP_v2.csv")
    ]
    for r in rows("event_mask_nights.csv"):
        if r["padding_min"] != "30":
            continue
        t = datetime.fromisoformat(r["utc"])
        phi = 2 * np.pi * ((t - EPOCH) / DAY) / 365.2422
        y = np.log(float(r["mid"]) / float(r["high"])) if int(r["blocks"]) >= 1080 else np.nan
        out = [r["utc"], np.cos(phi), np.sin(phi), y]
        for a, b in ((-6, -0.5), (0.5, 6)):
            start, end = t + a * DAY, t + b * DAY
            kinds = [group for time, group in windows if start <= time < end]
            out.extend([exposure(start, end, coverage), *(kinds.count(i) for i in range(3))])
        yield out


def residual(x, y):
    return y - x @ np.linalg.lstsq(x, y, rcond=None)[0]


def fit(records):
    dates = np.array([r[0] for r in records])
    years = np.array([d[:4] for d in dates])
    z = np.array([r[1:] for r in records])
    denom = z[:, [3, 7]]
    for key in ("adjusted", "nominal"):
        keep = (denom.min(axis=1) >= 0.9 * 5.5) if key == "adjusted" else np.ones(len(z), bool)
        for period, mask in (
            ("all", keep),
            ("early", keep & (dates < "1975")),
            ("late", keep & (dates >= "1975")),
        ):
            finite = mask & np.isfinite(z[:, 2])
            fixed = years[:, None] == np.unique(years[mask])
            base = np.column_stack([fixed, z[:, :2]])
            y = residual(base[finite], z[finite, 2])
            for i, group in enumerate(("5", "1+2", "others")):
                c = z[:, [4 + i, 8 + i]]
                rate = c / denom if key == "adjusted" else c / 5.5
                seasonal = 2 * np.linalg.lstsq(base[mask, :-1], rate[mask], rcond=None)[0][-1]
                adj = residual(base[finite], rate[finite])
                corr = np.corrcoef(y, adj.T)[0, 1:]
                yield [
                    key,
                    period,
                    group,
                    mask.sum(),
                    *c[mask].sum(axis=0).astype(int),
                    *rate[mask].mean(axis=0),
                    *seasonal,
                    finite.sum(),
                    *corr,
                ]


def main():
    data = list(counts())
    save(
        "stress_counts.csv",
        "utc feb_cos annual_sin log_ratio pre_days pre5 pre12 pre_other post_days post5 post12 post_other",
        ([*r[:3], r[3] if np.isfinite(r[3]) else "", *r[4:]] for r in data),
    )
    save(
        "stress_rate.csv",
        "exposure period group nights pre_n post_n pre_rate post_rate pre_delta post_delta matched pre_r post_r",
        fit(data),
    )


if __name__ == "__main__":
    main()
