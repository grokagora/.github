"""Test whether the seasonal rise is larger after lunar midnight on matched hours."""

from collections import defaultdict
from datetime import datetime
from hashlib import sha256

import numpy as np
from between_read import regular_blocks
from clock_io import HERE, day, rows, save
from obspy import UTCDateTime, read
from spectrum import BAND, HZ, spectrum


def measure():
    for r in rows("minute.csv") + rows("dial.csv"):
        if r["method"] != "hour":
            continue
        t = datetime.fromisoformat(r["center"])
        days = float(r["offset"])
        if abs(days) in (3, 3.5, 4, 4.5):
            path = HERE / ".raw" / "clock" / f"{t:%Y-%j-%H}.mseed"
        else:
            path = HERE / ".raw" / ("drop" if abs(days) == 5 else "") / f"{t:%Y-%j}.mseed"
        if sha256(path.read_bytes()).hexdigest() != r["sha256"]:
            raise ValueError(f"{path.name} changed")
        if not path.stat().st_size:
            continue
        c = UTCDateTime(t)
        clip = read(str(path), format="MSEED").slice(c - 1800, c + 1800, nearest_sample=False)
        parts = list(regular_blocks(clip))
        if sum(len(delta) for delta, _ in parts) < 180:
            continue
        d, mask = (np.vstack(v) for v in zip(*parts, strict=True))
        order = np.argsort((d**2).sum(1) / mask.sum(1), kind="stable")
        for pct in (100, 25):
            k = order[: len(d) * pct // 100]
            p = spectrum(d[k], mask[k])
            yield r["midnight"], int(days * 24), pct, p[BAND].sum(), p[HZ >= 10].sum()


def pairs(data, minimum):
    by_night = defaultdict(dict)
    for date, offset, mid, high in data:
        if min(mid, high) <= 0 or offset in by_night[date]:
            raise ValueError((date, offset))
        by_night[date][offset] = (mid, high, mid / high)
    for date, values in sorted(by_night.items()):
        matched = sorted(h for h in values if h > 0 and -h in values)
        if len(matched) >= minimum:
            for h in matched:
                yield date, h, values[-h], values[h]


def fit(sample, pct, points):
    dates, h, before, after = map(np.array, zip(*points, strict=True))
    nights, i, counts = np.unique(dates, return_inverse=True, return_counts=True)
    years = np.array([d[:4] for d in nights])
    phase = np.array([(day(d) - day("1972-02-01")) * 2 * np.pi / 365.2422 for d in dates])
    x = np.column_stack(
        (
            years[i, None] == np.unique(years),
            h[:, None] == np.unique(h)[1:],
            np.sin(phase),
            np.cos(phase),
        )
    )
    y = np.log(np.column_stack((before, after)))
    # Resample entire nights within year, keeping both sides together.
    rng = np.random.default_rng(50153)
    w = np.ones((5001, len(nights)))
    for year in np.unique(years):
        k = years == year
        w[1:, k] = rng.multinomial(k.sum(), np.full(k.sum(), 1 / k.sum()), size=len(w) - 1)
    w = w[:, i] / counts[i]
    xx = w @ (x[:, :, None] * x[:, None, :]).reshape(len(x), -1)
    xy = w @ (x[:, :, None] * y[:, None, :]).reshape(len(x), -1)
    b = (
        2
        * np.linalg.solve(
            xx.reshape(-1, x.shape[1], x.shape[1]), xy.reshape(-1, x.shape[1], y.shape[1])
        )[:, -1]
    )
    pct_change = np.expm1(b[0]) * 100
    for j, metric in enumerate(("mid", "high", "ratio")):
        diff = 100 * np.expm1(b[:, j + 3] - b[:, j])
        lo, hi = np.quantile(diff[1:], [0.025, 0.975])
        yield sample, pct, metric, len(nights), len(h), pct_change[j], pct_change[j + 3], diff[0], lo, hi


def main():
    hours = sorted(measure())
    save("mirror_hours.csv", "midnight hours kept_pct mid high", hours)
    others = rows("between_quiet_hours.csv")
    fits = []
    for pct in (100, 25):
        old = list(pairs(((d, h, m, b) for d, h, p, m, b in hours if p == pct and d < "1975"), 3))
        late = list(pairs(((d, h, m, b) for d, h, p, m, b in hours if p == pct and d >= "1975"), 3))
        new = list(
            pairs(
                (
                    (r["midnight"], int(r["hours"]), float(r["mid"]), float(r["high"]))
                    for r in others
                    if int(r["kept_pct"]) == pct
                ),
                2,
            )
        )
        common = {r[0] for r in new} & {r[0] for r in late}
        for sample, points in (
            ("1971_74", old),
            ("1975_77", late),
            ("between", new),
            ("matched", [r for r in late if r[0] in common]),
        ):
            fits.extend(fit(sample, pct, points))
    save(
        "mirror.csv", "sample kept_pct metric nights pairs before_pct after_pct relative_pct lo hi", fits
    )


if __name__ == "__main__":
    main()
