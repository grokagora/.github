"""Recompute Apollo 15 band power away from the corrected short-period catalog."""

import argparse
import csv
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import numpy as np
from obspy import read
from spectrum import BAND, HZ, save, slope, spectrum

HERE = Path(__file__).resolve().parent
DIGEST = "9c988bde7c696bc6ebdcb2c95bf2ab605b941af34296c03a5ee11d6e8d2dfa2a"
MARGINS = (-1, 0, 10, 30)
EPOCH = datetime(1972, 2, 1)


def rows(path):
    with path.open() as fp:
        return list(csv.DictReader(fp))


def catalog(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected S15_New_MQ_SP_v2.csv from Zenodo 25310670")
    result = []
    for r in rows(path):
        start, end = (datetime.strptime(r[k], "%Y/%m/%d %H:%M") for k in ("Start", "End"))
        if (
            r["Station"] != "15"
            or start >= end
            or start.strftime("%Y%j") != f"{r['YYYY']}{int(r['DOY']):03d}"
        ):
            raise ValueError(f"Check catalog row {r['ID']}")
        result.append((start, end, int(r["Type"])))
    return result


def timed_blocks(path, digest, center):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{path.name} digest")
    for tr in read(path, format="MSEED"):
        if (tr.stats.station, tr.stats.channel, tr.stats.sampling_rate) != ("S15", "SHZ", 53):
            raise ValueError(f"Unexpected channel or sampling rate in {path.name}")
        raw = tr.data[: len(tr.data) // 530 * 530].reshape(-1, 530)
        start = (tr.stats.starttime.datetime - center).total_seconds() + 10 * np.arange(len(raw))
        valid = raw != -1
        mask = valid[:, 1:] & valid[:, :-1]
        steps = np.where(mask, np.diff(raw.astype(float)), 0)
        peak = np.max(abs(steps), axis=1)
        keep = (
            (mask.sum(1) >= 390)
            & (peak > 0)
            & (peak <= 8)
            & (valid[:, 32:] == valid[:, :-32]).all(1)
            & (valid[:, :32].sum(1) == 28)
            & (mask[:, :32].sum(1) == 24)
        )
        yield start[keep], steps[keep], mask[keep]


def measure(root, row, events, reference):
    center = datetime.fromisoformat(row["utc"])
    path = root / ".raw" / f"{center:%Y-%j}.mseed"
    blocks = timed_blocks(path, row["sha256"], center)
    times, steps, mask = (np.concatenate(a) for a in zip(*blocks, strict=True))
    upper = times.max() + 10 + 60 * max(MARGINS)
    lower = times.min() - 60 * max(MARGINS)
    nearby = [
        ((a - center).total_seconds(), (b - center).total_seconds(), kind)
        for a, b, kind in events
        if (a - center).total_seconds() < upper and (b - center).total_seconds() > lower
    ]
    x = np.cos(2 * np.pi * (center - EPOCH).total_seconds() / (86400 * 365.2422))
    for minutes in MARGINS:
        use = np.ones(len(times), dtype=bool)
        kinds = []
        if minutes >= 0:
            pad = 60 * minutes
            for a, b, kind in nearby:
                if a - pad < 10800 and b + pad > -10800:
                    kinds.append(kind)
                use &= (times + 10 <= a - pad) | (times >= b + pad)
        if not use.any():
            raise ValueError(f"No blocks left for {path.name}")
        power = spectrum(steps[use], mask[use])
        if minutes == -1:
            for i in range(30, 80, 5):
                band = (HZ >= i / 10) & (HZ < (i + 5) / 10)
                if abs(power[band].sum() - float(reference[f"hz{i}"])) > 1e-8:
                    raise ValueError(f"Unmasked spectrum changed for {path.name}")
        counts = [kinds.count(i) for i in range(9)]
        yield row["utc"], minutes, use.sum(), x, power[BAND].sum(), power[HZ >= 10].sum(), *counts


def comparison(epochs, data):
    early = np.array([s < "1975" for s in epochs])
    for j, minutes in enumerate(MARGINS[1:], 1):
        keep = data[:, j, 0] >= 1080
        for period, use in (("before", early & keep), ("later", ~early & keep), ("all", keep)):
            for mode, i in (("original", 0), ("masked", j)):
                n, x, mid, high = data[use, i, :4].T
                if min(mid.min(), high.min()) <= 0:
                    raise ValueError("Nonpositive band power")
                pct = 100 * np.expm1(2 * slope(x, np.log(mid / high)))
                yield minutes, period, mode, len(n), int(n.sum()), 2 * slope(x, mid), pct


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    events = catalog(args.catalog or args.root / ".raw" / "S15_New_MQ_SP_v2.csv")
    original = {
        r["midnight"]: r
        for r in rows(args.root / "season_shape.csv")
        if r["station"] == "S15" and r["offset_d"] == "0"
    }
    nights = rows(args.root / "midnights.csv")
    epochs = [r["utc"] for r in nights]
    if len(epochs) != 76 or set(epochs) != original.keys():
        raise ValueError("Expected the same 76 midnights")
    readings = [m for r in nights for m in measure(args.root, r, events, original[r["utc"]])]
    data = np.array([r[2:] for r in readings]).reshape(76, len(MARGINS), -1)
    save(
        "event_mask_nights.csv",
        "utc padding_min blocks feb_cos mid high type0 type1 type2 type3 type4 type5 type6 type7 type8",
        readings,
        args.check,
    )
    save(
        "event_mask.csv",
        "padding_min period mode nights blocks mid_delta ratio_pct",
        comparison(epochs, data),
        args.check,
    )


if __name__ == "__main__":
    main()
