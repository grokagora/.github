"""Compare the incremental spectrum of nighttime power, thermal candidates and eclipses."""

import numpy as np
from between_read import regular_blocks
from clock_io import rows, save
from obspy import UTCDateTime
from shadow_bands import recording
from stress_read import LABELS, bands

DRAWS = 5000


def eclipse_shapes():
    dates = {r["date"] for r in rows("shadow_contrasts.csv") if r["phase"] == "peak"}
    source = {(r["date"], r["side"], r["phase"]): r for r in rows("shadow_bands.csv")}
    values = {}
    for r in rows("shadow_schedule.csv"):
        key = r["date"], r["side"]
        if key[0] not in dates:
            continue
        stream, digest = recording(r)
        for k in ("before", "after", "peak", "ingress", "egress"):
            ref = source[*key, k]
            if digest != ref["sha256"]:
                raise ValueError(key)
            t = UTCDateTime(r[k])
            clip = stream.slice(t - 1800, t + 1800, nearest_sample=False)
            d, m = (np.vstack(z) for z in zip(*regular_blocks(clip), strict=True))
            s = bands(d, m)
            if abs(s[:10].sum() - float(ref["mid"])) > 1e-8:
                raise ValueError(key)
            values[*key, k] = s
    for date in sorted(dates):
        for label, phases in [("peak", ["peak"]), ("edges", ["ingress", "egress"])]:
            delta = []
            for side in ("0", "-1", "1"):
                main = np.mean([values[date, side, k] for k in phases], axis=0)
                baseline = (values[date, side, "before"] + values[date, side, "after"]) / 2
                delta.append(main - baseline)
            yield [date, label, *(delta[0] - (delta[1] + delta[2]) / 2)]


def values(records):
    return np.array([[float(r[k]) for k in LABELS] for r in records])


def seasonal(records, rng):
    years = np.array([r["midnight"][:4] for r in records])
    x = np.array([float(r["feb_cos"]) for r in records])
    y = values(records)
    numerator = np.zeros((DRAWS + 1, len(LABELS)))
    denominator = np.zeros(DRAWS + 1)
    for year in np.unique(years):
        ix = np.flatnonzero(years == year)
        pick = np.vstack([ix, rng.choice(ix, (DRAWS, len(ix)))])
        z = x[pick]
        z -= z.mean(axis=1, keepdims=True)
        numerator += np.einsum("ij,ijk->ik", z, y[pick])
        denominator += (z * z).sum(axis=1)
    return 2 * numerator / denominator[:, None]


def resample(y, dates, rng):
    unique, idx = np.unique(dates, return_inverse=True)
    m = len(unique)
    weight = rng.multinomial(m, np.ones(m) / m, DRAWS)[:, idx]
    return np.vstack([y.mean(axis=0), weight @ y / weight.sum(axis=1, keepdims=True)])


def cosine(a, b):
    return np.sum(a * b, axis=-1) / (np.linalg.norm(a, axis=-1) * np.linalg.norm(b, axis=-1))


def diagnostics(a, b):
    # All bins but the last are half-hertz bands. The final one pools 10 to 26.5 Hz.
    core = a[:, :10].sum(axis=1)
    scale = core / b[:, :10].sum(axis=1)
    expected = scale[:, None] * b
    return np.column_stack(
        [
            cosine(a[:, :14], b[:, :14]),
            cosine(a[:, :10], b[:, :10]),
            scale,
            np.linalg.norm(a[:, :14] - expected[:, :14], axis=1) / np.linalg.norm(a[:, :14], axis=1),
            a[:, 10:14].sum(axis=1),
            expected[:, 10:14].sum(axis=1),
            (a - expected)[:, 10:14].sum(axis=1),
            a[:, 14],
            expected[:, 14],
            (a - expected)[:, 14],
        ]
    )


def main():
    rng = np.random.default_rng(15053)
    events = [r for r in rows("stress_events.csv") if r["hz30"]]
    all_nights = rows("stress_nights.csv")
    samples = {
        "early": [r for r in all_nights if r["midnight"] < "1975"],
        "late": [r for r in all_nights if r["midnight"] >= "1975"],
        "all": all_nights,
    }
    changes = {k: seasonal(v, rng) for k, v in samples.items()}
    templates = {}
    output = [
        [label, "season", len(samples[label]), len(samples[label]), "", *v[0]]
        for label, v in changes.items()
    ]
    for k in ("5", "1", "2"):
        for method in ("mean", "clean_flanks", "median"):
            selected = [
                r
                for r in events
                if r["type"] == k
                and (method != "clean_flanks" or r["pre_overlap"] == r["post_overlap"] == "0")
            ]
            y = values(selected)
            dates = np.array([r["midnight"] for r in selected])
            reduce = np.median if method == "median" else np.mean
            index = np.searchsorted(np.unique(dates), dates)
            half = [reduce(y[index % 2 == i], axis=0) for i in range(2)]
            match = cosine(half[0][:14], half[1][:14])
            templates[k, method] = (
                np.atleast_2d(reduce(y, axis=0)) if method == "median" else resample(y, dates, rng)
            )
            output.append([k, method, len(y), len(np.unique(dates)), match, *templates[k, method][0]])
    eclipse = list(eclipse_shapes())
    save("stress_eclipses.csv", "date phase " + " ".join(LABELS), eclipse)
    for phase in ("peak", "edges"):
        y = np.array([r[2:] for r in eclipse if r[1] == phase])
        templates["eclipse", phase] = resample(y, np.arange(len(y)), rng)
        output.append(["eclipse", phase, len(y), len(y), "", *y.mean(axis=0)])
    save("stress_profiles.csv", "source method windows nights repeat " + " ".join(LABELS), output)
    results = []
    for label, a in changes.items():
        for (k, method), b in templates.items():
            n = len(b)
            stats = diagnostics(a[:n], b)
            results.append([label, k, method, "fit", *stats[0]])
            if n > 1:
                for q, v in zip(
                    ("lo", "hi"), np.quantile(stats[1:], [0.025, 0.975], axis=0), strict=True
                ):
                    results.append([label, k, method, q, *v])
    save(
        "stress_fits.csv",
        "period source method summary cosine core_cosine scale relative_error observed8 expected8 residual8 observed10 expected10 residual10",
        results,
    )


if __name__ == "__main__":
    main()
