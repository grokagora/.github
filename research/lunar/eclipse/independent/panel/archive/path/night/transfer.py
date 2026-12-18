"""Replay the three-site sampling and common-calendar comparisons."""

import argparse
from datetime import datetime, timedelta

import numpy as np
from heat import EPOCH, YEAR
from raw import HERE
from receivers import read, save
from sampling import compare, windows
from singles import summary

SITES = ("S14", "S15", "S16")
OFFSETS = (-1, 0, 1)


def calendar(data):
    complete = sorted(d for d in data if len(data[d]) == len(SITES) * len(OFFSETS))
    for label, days in [("all", complete), ("late", [d for d in complete if d >= "1975"])]:
        for offset in OFFSETS:
            times = [datetime.fromisoformat(d) + timedelta(days=offset) for d in days]
            t = np.array([(dt - EPOCH).total_seconds() / (86400 * YEAR) for dt in times])
            design = np.column_stack([np.ones(len(t)), np.cos(2 * np.pi * t), t])
            values = np.log([[data[d][s, offset] for s in SITES] for d in days])
            years = np.array([dt.year for dt in times])
            for i, site in enumerate((*SITES, "ratio", "S15/S16")):
                if site == "ratio":
                    y = values[:, 1] - values[:, [0, 2]].mean(axis=1)
                elif site == "S15/S16":
                    y = values[:, 1] - values[:, 2]
                else:
                    y = values[:, i]
                effects = []
                for k in (2, 3):
                    coef = np.linalg.lstsq(design[:, :k], y, rcond=None)[0][1]
                    effects.append(np.expm1(2 * coef) * 100)
                deleted = []
                for year in np.unique(years):
                    keep = years != year
                    coef = np.linalg.lstsq(design[keep, :2], y[keep], rcond=None)[0][1]
                    deleted.append(np.expm1(2 * coef) * 100)
                effects.extend([np.min(deleted, axis=0), np.max(deleted, axis=0)])
                for q, pair in zip(("p10", "p50", "p90"), np.array(effects).T, strict=True):
                    yield [label, offset, site, q, len(days), *np.round(pair, 5)]


def replay(check):
    log, scores, trials, data = [], [], [], {}
    sources = read(HERE / "simultaneous.csv")
    fields = list(read(HERE / "sampling.csv")[0])
    for site in SITES:
        dates = [r["utc"] for r in sources if r["station"] == site]
        records = []
        for offset in OFFSETS:
            batch = [windows(d, offset, site) for d in dates]
            for stats, _ in compare(offset, batch):
                scores.append([site, *stats])
            for numbers, _, _, blocks in batch:
                record = dict(zip(fields, numbers, strict=True))
                records.append(record)
                high = ""
                if record["blocks"] >= 1080:
                    q = np.nanquantile(blocks, [0.1, 0.5, 0.9])
                    data.setdefault(record["utc"], {})[site, offset] = q
                    high = round(q[2], 9)
                log.append([site, *numbers, high])
        trials.extend([site, *r] for r in summary(records, site, OFFSETS))
    save("transfer.csv", ["station", *fields, "p90"], log, check)
    save("transfer_scores.csv", ["station", *read(HERE / "sampling_scores.csv")[0]], scores, check)
    save("transfer_trials.csv", ["station", *read(HERE / "singles.csv")[0]], trials, check)
    save(
        "transfer_calendar.csv",
        [
            "span",
            "offset_d",
            "station",
            "outcome",
            "dates",
            "contrast_pct",
            "drift_adjusted_pct",
            "omit_year_min_pct",
            "omit_year_max_pct",
        ],
        calendar(data),
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
