"""Check the frozen inputs, TESS contrasts and eclipse timing using archived tables only."""

from collections import Counter
import csv
from hashlib import sha256
from math import isclose, isfinite
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
FROZEN = {
    "predictions.csv": "b93c02da1e6ec45c8e8a7e3bcab10ba6f2007e1813015f145c5faabb147f74aa",
    "protocol.md": "0af8513b3665afdca547fb3cfc1fefa69d5a4ca924df9efdc29cdf38fd581283",
}
# Number of events and number positive, in order of primary then secondary.
EXPECTED = {
    "233159149": ((33, 33), (27, 27)),
    "236763654": ((8, 6), (8, 7)),
    "233531359": ((25, 25), (27, 27)),
}
KINDS = ("primary", "secondary")
SHIFTS = {sign * k / 200 for k in range(10, 91) for sign in (-1, 1)}


def read(name):
    with (HERE / f"{name}.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_group(star, kind, events, shifts, result):
    tic = star["tic"]
    label = f"{tic} {kind}"
    period = float(star["period_day"])
    zero = float(star["primary_hmjd"]) - 56999.5 + .0008
    if kind == "secondary":
        zero += period * float(star["second_phase"])
    centers = [float(r["center_btjd"]) for r in events]
    cycles = [round((t - zero) / period) for t in centers]
    require(len(set(cycles)) == len(events), f"Duplicate eclipse in {label}")
    for t, n in zip(centers, cycles):
        require(isclose(t, zero + n * period, rel_tol=0, abs_tol=5.1e-8), f"Off ephemeris in {label}")

    sectors = {int(r["sector"]) for r in events}
    planned = {14, 40, 48, 53} if tic == "236763654" else {14, 21, 24, 40, 48, 53}
    require(sectors == planned, f"Sector mismatch in {label}")
    phases = [float(r["phase_shift"]) for r in shifts]
    require(len(phases) == len(SHIFTS) and set(phases) == SHIFTS, f"Wrong controls for {label}")

    values = [float(r["missing_e_per_s"]) for r in events]
    controls = [float(r["median_e_per_s"]) for r in shifts]
    require(all(map(isfinite, values + controls)), f"Invalid measurement in {label}")
    positive = sum(x > 0 for x in values)
    require((len(values), positive) == EXPECTED[tic][KINDS.index(kind)], f"Changed event counts for {label}")
    for field, count in (("events", len(values)), ("positive", positive),
                         ("sectors", len(sectors)), ("controls", len(controls))):
        require(int(result[field]) == count, f"Incorrect {field} in {label}")

    target, best, center = median(values), max(controls), median(controls)
    mad = median(abs(x - center) for x in controls)
    require(mad > 1e-5, f"Degenerate control scatter in {label}")
    require(abs(float(result["median_e_per_s"]) - target) <= 1.01e-5, f"Wrong median for {label}")
    require(float(result["best_control"]) == best, f"Wrong maximum for {label}")
    # Input contrasts were rounded to five places. Both a difference of medians
    # and the median absolute deviation can therefore move by at most 1e-5.
    lower = (target - center - 1e-5) / (1.4826 * (mad + 1e-5))
    upper = (target - center + 1e-5) / (1.4826 * (mad - 1e-5))
    require(lower - .00005 <= float(result["robust_score"]) <= upper + .00005,
            f"Wrong robust score for {label}")
    passed = (len(values) >= 6 and len(sectors) >= 3 and 4 * positive >= 3 * len(values)
              and len(controls) >= 140 and target > max(best, 0) and lower >= 5)
    require(passed and result["pass"] == "1", f"Decision mismatch for {label}")


def verify_timing(star, diagnostics):
    tic = star["tic"]
    bands = [r for r in read("bands") if r["tic"] == tic]
    require(Counter(r["band"] for r in bands) == {"r": 2, "g": 2, "i": 2}, "Missing ZTF band fits")
    require(len({r["oid"] for r in bands}) == 6, "Repeated ZTF fit")
    for row in bands:
        period = float(row["period_day"])
        shift = (float(row["phase"]) - .5) * period * 1440
        # Phase has six decimals and the published shift has two.
        require(abs(shift - float(row["shift_min"])) <= .00501 + period * 1440 * .5e-6,
                f"Inconsistent timing for {row['oid']}")
    shifts = [float(r["shift_min"]) for r in bands]
    require((min(shifts), max(shifts)) == (-27.88, -21.95), "ZTF shift range changed")
    ztf = (float(star["second_phase"]) - .5) * float(star["period_day"]) * 1440
    primary, secondary = [float(diagnostics[tic, kind]["shift_min"]) for kind in KINDS]
    tess = ztf + secondary - primary
    require(round(ztf, 2) == -24.59 and round(tess, 2) == -23.30, "Secondary offset changed")
    print(f"TIC {tic} secondary leads half a cycle by {-ztf:.2f} min in ZTF and {-tess:.2f} min in TESS")


def main():
    for name, digest in FROZEN.items():
        require(sha256((HERE / name).read_bytes()).hexdigest() == digest, f"Frozen {name} changed")
    stars = {r["tic"]: r for r in read("predictions")}
    groups = {(tic, kind) for tic in stars for kind in KINDS}
    tables = {}
    for name in ("events", "shifts", "results", "diagnostics"):
        rows = read(name)
        keyed = {(r["tic"], r["type"]) for r in rows}
        require(keyed == groups, f"Wrong targets in {name}")
        if name in ("results", "diagnostics"):
            require(len(rows) == len(groups), f"Duplicated rows in {name}")
        tables[name] = {key: [r for r in rows if (r["tic"], r["type"]) == key] for key in groups}
    for tic, kind in sorted(groups):
        key = tic, kind
        verify_group(stars[tic], kind, tables["events"][key], tables["shifts"][key], tables["results"][key][0])
    verify_timing(stars["233159149"], {key: rows[0] for key, rows in tables["diagnostics"].items()})
    print("Verified 128 TESS event times and contrasts, 972 shifted controls and six passing tests")


if __name__ == "__main__":
    main()
