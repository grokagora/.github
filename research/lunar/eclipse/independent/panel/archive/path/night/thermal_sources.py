"""Compare the timing of published Apollo 17 source candidates with Apollo 15 power."""

import subprocess
from collections import defaultdict
from datetime import datetime, timedelta
from hashlib import sha256

import numpy as np
from clock_io import HERE, rows, save
from ground_archive import directory
from ground_compare import compare
from ground_waves import process, stacks, summarize

URL = "https://api.github.com/repositories/837396741/contents/catalogs"
REVISION = "b89367fbd6d2a9f6c8490c34b6dc81d8a2dfe282"
CLASS = "final_catalogs/LM_vs_boulder_vs_other"
END = "_catalog_HQ_avg_event_stats.csv"
FILES = {
    "rock": (
        f"{CLASS}/boulderquakes{END}",
        "1d1f25d31798f4e73f9ba6751812ecde59f9bd1512e85ba5139fcbeb2f8e7ef8",
    ),
    "module": (
        f"{CLASS}/A17_LM{END}",
        "192ade878999a5d2cc76a297613d98c96b2b2c5519ab6cb42ca4f4f3543e9963",
    ),
    "other": (
        f"{CLASS}/A17_other{END}",
        "4de0443f3e44ad4c79c6c07d7add7ed5d6aa209cfd3d6b347b24fc8c86cba542",
    ),
    "all": (
        f"final_catalogs/A17_moonquakes{END}",
        "3ed840ebe588c32a9d913c043b671c4ced10cc0345a72d852d7ab23cb6bb3658",
    ),
    "phase": (
        "temperature/thermally_defined_night_sunrise_sunset_times.csv",
        "614f7d5be0be4b88fceacf739e892bf0e6839a83f35a2c2926e088ed00e1dca4",
    ),
}
CLASSES = ("rock", "module", "other")
HOUR = timedelta(hours=1)
stamp = datetime.fromisoformat


def source(key):
    name, digest = FILES[key]
    file = HERE / ".raw" / "thermal_sources" / name.split("/")[-1]
    if not file.exists():
        file.parent.mkdir(parents=True, exist_ok=True)
        url = f"{URL}/{name}?ref={REVISION}"
        raw = subprocess.check_output(
            [
                "curl",
                "-fsSL",
                "--retry",
                "2",
                "--max-time",
                "75",
                "-H",
                "Accept: application/vnd.github.raw+json",
                url,
            ]
        )
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Download changed for {key}")
        file.write_bytes(raw)
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(file.name)
    return rows(file)


def catalog():
    all_events = source("all")
    remaining = {r["evid"]: r["avg_picktime_SNR"] for r in all_events}
    if len(remaining) != len(all_events):
        raise ValueError("Duplicate event")
    times = {}
    for key in CLASSES:
        times[key] = []
        for r in source(key):
            if remaining.pop(r["evid"]) != r["avg_picktime_SNR"]:
                raise ValueError(r["evid"])
            times[key].append(stamp(r["avg_picktime_SNR"]))
    if remaining:
        raise ValueError("Incomplete partition")
    return times


def counts(times, a, b):
    return [sum(a <= t < b for t in times[key]) for key in CLASSES]


def phase_counts(times, lookup):
    lengths = defaultdict(list)
    for name, file in lookup.items():
        t = datetime.strptime(name[:8] + name[16:18], "%Y%m%d%H")
        lengths[t].append(file.compress_size)
    # Almost empty compressed members flag possible gaps but do not measure exposure.
    if len(lengths) != 6061 or any(len(v) != 4 for v in lengths.values()):
        raise ValueError("Unexpected geophone inventory")
    sparse = [t for t, v in lengths.items() if max(v) < 10000]
    sparse_starts = set(sparse)
    if any(
        t.replace(minute=0, second=0, microsecond=0) in sparse_starts
        for events in times.values()
        for t in events
    ):
        raise ValueError("Cataloged event in flagged hour")
    power = {stamp(r["utc"]): float(r["ratio"]) for r in rows("power_dates.csv") if r["screen"] == "all"}
    phases = {}
    for r in source("phase"):
        label = r["interval_name"]
        a, b = stamp(r["start times"]), stamp(r["end times"])
        duration = (b - a) / HOUR
        bad = sum(max(0, (min(t + HOUR, b) - max(t, a)) / HOUR) for t in sparse)
        complete = int(a >= min(lengths) and b <= max(lengths) + HOUR)
        if label.startswith("night"):
            (midnight,) = [t for t in power if a <= t < b]
            site = [midnight.isoformat(), power[midnight]]
        else:
            site = ["", ""]
        phases[label] = [
            a.isoformat(),
            b.isoformat(),
            duration,
            bad,
            complete,
            *site,
            *counts(times, a, b),
        ]
    save(
        "thermal_source_phases.csv",
        "phase start stop hours sparse complete midnight hadley rock module other",
        [[key, *row] for key, row in phases.items()],
    )
    return phases


def correlation(x, y):
    if np.count_nonzero(y) < 3 or not np.ptp(y):
        return ""
    return np.corrcoef(x, y)[0, 1]


def fits(label, dates, hadley, values):
    day = np.array([(stamp(t) - stamp(dates[0])) / HOUR / 24 for t in dates])
    design = np.column_stack([np.ones(len(day)), day])
    for key, rate in zip(CLASSES, np.array(values).T, strict=True):
        raw = correlation(hadley, rate)
        trend = ""
        if raw != "":
            z = np.column_stack([hadley, rate])
            trend = np.corrcoef((z - design @ np.linalg.lstsq(design, z, rcond=None)[0]).T)[0, 1]
        yield [
            label,
            key,
            len(day),
            np.count_nonzero(rate),
            raw,
            trend,
            *[correlation(np.delete(hadley, j), np.delete(rate, j)) for j in range(len(dates))],
            *([""] * (9 - len(day))),
        ]


def phase_fits(phases):
    for offsets in ([("night", 0)], [("sunrise", -1), ("sunset", -1), ("sunrise", 0), ("sunset", 0)]):
        good = [
            i
            for i in range(1, 10)
            if phases[f"night{i}"][4] and all(phases.get(f"{p}{i + j}", [0] * 5)[4] for p, j in offsets)
        ]
        nights = [phases[f"night{i}"] for i in good]
        dates = [r[5] for r in nights]
        hadley = np.log([r[6] for r in nights])
        for p, j in offsets:
            spans = [phases[f"{p}{i + j}"] for i in good]
            label = "night" if p == "night" else ("prior_" if j < 0 else "next_") + p
            for suffix, cut in (("", False), ("_screen", True)):
                rates = [24 * np.array(r[7:]) / (r[2] - cut * r[3]) for r in spans]
                yield from fits(label + suffix, dates, hadley, rates)


def shared(times):
    matched = []
    for r in rows("ground_hours.csv"):
        if not r["arrival"]:
            continue
        t = stamp(r["center"])
        matched.append(
            [
                r["midnight"],
                r["center"],
                int(r["hours"]),
                int(r["segments"]),
                float(r["hadley"]),
                *counts(times, t - HOUR / 2, t + HOUR / 2),
                sum(counts(times, t - HOUR, t + HOUR)),
            ]
        )
    save(
        "thermal_source_hours.csv",
        "midnight center hours segments hadley rock module other expanded",
        matched,
    )
    return matched


def hour_fits(matched):
    for label, limit in (("shared", 89), ("dense", 159)):
        subset = [r for r in matched if r[3] >= limit]
        date = np.array([r[0] for r in subset])
        offsets = np.array([r[2] for r in subset])
        y = np.log([r[4] for r in subset])
        for offset in np.unique(offsets):
            y[offsets == offset] -= y[offsets == offset].mean()
        group = date[:, None] == np.unique(date)
        values = np.column_stack([y, np.array([r[5:8] for r in subset])])
        means = group.T @ values / group.sum(0)[:, None]
        yield from fits(label, np.unique(date), means[:, 0], means[:, 1:])


def removal(matched, lookup):
    hashes = {r["file"]: r["sha256"] for r in rows("ground_archive.csv")}
    hours, records = process(2, lookup, hashes)
    if [r[2] for r in hours if r[5] != ""] != [r[1] for r in matched]:
        raise ValueError("Shared hours changed")
    summaries = []
    for mode in ("full", "remove", "expanded"):
        pairs = []
        retained = set()
        for r, z in zip(matched, records, strict=True):
            if (mode == "remove" and sum(r[5:8])) or (mode == "expanded" and r[8]):
                continue
            pairs.append(z)
            retained.add(r[1])
        _, stats = compare([r for r in rows("ground_hours.csv") if r["center"] in retained])
        summaries.extend([[mode, *r] for r in stats])
        for key, window, zero, rms, _, _, _, _, lag, peak in summarize(stacks(pairs)):
            if window == "arrival":
                yield [mode, len(pairs), len({z[0] for z in pairs}), key, zero, rms, lag, peak]

    save("thermal_source_comparison.csv", "screen comparison arrival ratio near far shift", summaries)


if __name__ == "__main__":
    lookup = directory()
    times = catalog()
    phases = phase_counts(times, lookup)
    matched = shared(times)
    save(
        "thermal_source_fits.csv",
        "sample class nights nonzero r detrended " + " ".join(f"omit_{j + 1}" for j in range(9)),
        [*phase_fits(phases), *hour_fits(matched)],
    )
    save(
        "thermal_source_waves.csv",
        "screen hours nights set zero rms pos_lag pos_peak",
        removal(matched, lookup),
    )
