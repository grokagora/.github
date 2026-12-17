"""Fit compact sunrise readers on early mornings, then scan without dates."""

import argparse
import csv
import gzip
import json
import math
from datetime import datetime, timedelta

import numpy as np

from continuous_bins import METHODS
from continuous_fetch import BEGIN, END, HERE, intervals
from rank import save

SPLIT = datetime(1975, 7, 1)
MONTH = 29.53059 * 48
STATIONS = ("14", "15", "16")
READERS = ("bit", "value")
FEATURES = ("search", "adjacent", "energy", "band")
SPANS = (24, 48, 96)
QUANTILES = (20, 35, 50, 65, 75, 85, 90, 95, 98, 99)
PLAN = HERE / "dawn_rules.json"


def rows(early):
    if (HERE / "halfhours.csv.gz").exists():
        with gzip.open(HERE / "halfhours.csv.gz", "rt") as fp:
            next(fp)
            yield from csv.reader(fp)
        return
    if not early:
        raise FileNotFoundError("Run continuous_bins.py first")
    for start, _, path in intervals():
        if start >= SPLIT:
            break
        with path.with_suffix(".csv").open() as fp:
            yield from csv.reader(fp)


def recordings(early):
    cuts = SPLIT.isoformat(timespec="minutes")
    data = []
    for row in rows(early):
        if early and row[0] >= cuts:
            break
        if not early and row[0] < cuts:
            continue
        data.append([float(x) if x else np.nan for x in row[2:]])
    bins = ((SPLIT - BEGIN) if early else (END - SPLIT)).days * 48
    x = np.array(data).reshape(bins, 3, 7)
    x[x[:, :, 0] < 90] = np.nan
    return x[:, :, 1:]


def sunrises(station, start, end):
    with (HERE / "geometry/horizon.csv").open() as fp:
        times = [
            datetime.fromisoformat(r["utc"][:-1])
            for r in csv.DictReader(fp)
            if r["station"] == "S" + station and r["event"] == "sunrise"
        ]
    return np.array([(t - start).total_seconds() / 1800 for t in times if start <= t < end])


def alarms(scores):
    count = math.ceil(len(scores) / MONTH)
    work = scores.copy()
    selected = []
    for _ in range(count):
        peak = int(np.argmax(work))
        if not np.isfinite(work[peak]):
            break
        selected.append(peak)
        work[max(0, peak - 143) : peak + 144] = -np.inf
    return np.array(selected)


def distances(truth, predicted):
    if not len(predicted):
        return np.full(len(truth), np.inf)
    return abs(truth[:, None] - predicted[None, :]).min(axis=1)


def model(x, truth, width, weighted):
    offsets = np.arange(-width, width)
    idx = np.rint(truth).astype(int)
    idx = idx[(idx >= width) & (idx + width <= len(x))]
    examples = x[idx[:, None] + offsets]
    prototype = np.nanmean(examples, axis=0)
    weights = np.abs(prototype - np.nanmean(x)) if weighted else np.ones(len(offsets))
    return {"mean": prototype.round(8).tolist(), "weight": weights.round(8).tolist()}


def similarity(x, template):
    center = np.array(template["mean"])
    weight = np.array(template["weight"])
    valid = np.isfinite(x).astype(float)
    y = np.nan_to_num(x)
    n = len(weight)
    # Weighted squared error, excluding missing bins, evaluated at bin boundaries.
    den = np.correlate(valid, weight, "same")
    loss = (
        np.correlate(y * y, weight, "same")
        - 2 * np.correlate(y, weight * center, "same")
        + np.correlate(valid, weight * center**2, "same")
    )
    quality = np.correlate(valid, np.ones(n), "same")
    score = np.full(len(x), -np.inf)
    use = (quality >= 0.8 * n) & (den >= 0.75 * weight.sum()) & (den > 0)
    score[use] = np.round(-loss[use] / den[use], 10)
    return score


def encode(values, transform):
    if "cut" in transform:
        return np.where(np.isfinite(values), (values > transform["cut"]).astype(float), np.nan)
    lo, hi = transform["limits"]
    return np.clip((np.log(np.maximum(values, 1e-8)) - lo) / (hi - lo), 0, 1)


def transforms(values, kind):
    if kind == "bit":
        for cut in np.unique(np.nanpercentile(values, QUANTILES)):
            yield {"cut": float(cut)}
        return
    logged = np.log(np.maximum(values, 1e-8))
    for q in (0, 1, 5, 10):
        lo, hi = np.nanpercentile(logged, [q, 100 - q])
        if hi > lo:
            yield {"limits": [float(lo), float(hi)]}


def choose(site, truth, reader):
    best = None
    for name in FEATURES:
        values = site[:, METHODS.index(name)]
        for transform in transforms(values, reader):
            x = encode(values, transform)
            for width in SPANS:
                for weighted in (False, True):
                    template = model(x, truth, width, weighted)
                    selected = alarms(similarity(x, template))
                    errors = distances(truth, selected)
                    key = (
                        int(sum(errors <= 2)),
                        int(sum(errors <= 6)),
                        -float(np.minimum(12, errors).sum()),
                        -width,
                    )
                    if best is None or key > best[0]:
                        best = (
                            key,
                            dict(
                                feature=name,
                                transform=transform,
                                width=width,
                                weighted=weighted,
                                **template,
                            ),
                        )
    return best


def train(data):
    rules = {}
    for i, station in enumerate(STATIONS):
        truth = sunrises(station, BEGIN, SPLIT)
        rules[station] = {}
        for reader in READERS:
            key, spec = choose(data[:, i], truth, reader)
            rules[station][reader] = spec
            print(
                station,
                reader,
                len(truth),
                key,
                spec["feature"],
                spec["transform"],
                spec["weighted"],
            )
    return json.dumps(rules, separators=(",", ":"), allow_nan=False) + "\n"


def utc(slot):
    return SPLIT + timedelta(seconds=round(1800 * float(slot)))


def alarms_for(site, station, rules, reader):
    if reader == "calendar":
        reference = sunrises(station, BEGIN, SPLIT)[-1] - (SPLIT - BEGIN).days * 48
        series = reference + np.arange(1, math.ceil(len(site) / MONTH) + 1) * MONTH
        return series[series < len(site)], None
    spec = rules[station]["value" if reader == "coverage" else reader]
    values = site[:, METHODS.index(spec["feature"])]
    if reader == "coverage":
        # Derived only from early validity and later gaps. No measured amplitudes.
        first = recordings(True)[:, STATIONS.index(station), 0]
        template = model(
            np.isfinite(first).astype(float), sunrises(station, BEGIN, SPLIT), 48, True
        )
        x = np.isfinite(values).astype(float)
    else:
        template = spec
        x = encode(values, spec["transform"])
    scores = similarity(x, template)
    selected = alarms(scores)
    return selected, scores[selected]


def test(data, rules):
    for i, station in enumerate(STATIONS):
        truth = sunrises(station, SPLIT, END)
        for reader in (*READERS, "calendar", "coverage"):
            predicted, scores = alarms_for(data[:, i], station, rules, reader)
            for k, point in enumerate(predicted):
                expected = truth[np.argmin(abs(point - truth))]
                error = int((utc(point) - utc(expected)).total_seconds())
                score = "" if scores is None else f"{scores[k]:.10f}"
                yield (
                    station,
                    reader,
                    k + 1,
                    utc(point).isoformat(),
                    score,
                    utc(expected).isoformat(),
                    error,
                )
            errors = distances(truth, predicted)
            print(
                station,
                reader,
                len(truth),
                len(predicted),
                sum(errors <= 2),
                sum(errors <= 6),
                round(float(np.median(errors) * 30), 1),
            )


def pack(data, rules):
    streams = []
    for i, station in enumerate(STATIONS):
        spec = rules[station]["bit"]
        features = data[:, i, METHODS.index(spec["feature"])]
        binary = encode(features, spec["transform"])
        streams.append(np.stack([binary == 1, np.isfinite(binary)]))
    return np.packbits(np.stack(streams), axis=-1).tobytes()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["train", "test"])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.part == "train":
        trained = train(recordings(True))
        if args.check:
            if PLAN.read_text() != trained:
                raise ValueError("Check dawn_rules.json")
        else:
            PLAN.write_text(trained)
    else:
        rules = json.loads(PLAN.read_text())
        data = recordings(False)
        binary = pack(data, rules)
        output = HERE / "dawn.bin"
        if args.check:
            if output.read_bytes() != binary:
                raise ValueError("Check dawn.bin")
        else:
            output.write_bytes(binary)
        header = ("station", "reader", "rank", "utc", "score", "nearest_utc", "error_s")
        save("dawn_alarms", header, test(data, rules), args.check)
