"""Recalculate the aggregate tests. Optionally replay two local ESA Gaia CCD exports."""

import argparse
import csv
from math import cos, floor, fsum, isclose, isfinite, sin, sqrt, tau
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
SOURCES = {"binary": "2077203143930285312", "host": "2077203178296653056"}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def periods():
    expected = {
        "pooled": (221, 395, 0.935),
        "matched": (205, 205, 0.940),
        "cw": (205, 205, -6.755),
        "ccw": (205, 205, 5.289),
        "opposite": (205, 205, -2.057),
        "alternate_A": (117, 204, 0.995),
        "alternate_B": (104, 191, 0.935),
    }
    rows = read(HERE / "ztf.csv")
    require([r["fit"] for r in rows] == list(expected), "Missing or reordered ZTF fits")
    for row in rows:
        key = row["fit"]
        a, b = float(row["early_cpd"]), float(row["late_cpd"])
        require(5.846 <= a <= 5.850 and 5.846 <= b <= 5.850, key)
        change = 86400 / b - 86400 / a
        observed = int(row["early_n"]), int(row["late_n"]), round(change, 3)
        require(observed == expected[key], f"Check {key} image counts and period change")
        lo, hi = float(row["low_s"]), float(row["high_s"])
        require(lo < change < hi and (lo < 0 < hi) == (key in {"cw", "ccw", "opposite"}), key)
        require(int(row["draws"]) == (999 if key.startswith("alternate") else 3000), key)
        print(f"{key}: {change:+.3f} s [{lo:+.3f}, {hi:+.3f}]")
    return float(next(r for r in rows if r["fit"] == "matched")["early_cpd"])


def visits(path, source):
    result = []
    for row in read(path):
        require(row["source_id"] == SOURCES[source], f"Wrong source in {path.name}")
        times, flux = ([float(s) for s in row[k].strip("()").split(",")] for k in ("af_obs_time", "af_flux"))
        require(len(times) == len(flux) == 9, "Expected Gaia AF1–9")
        samples = [(t, v) for t, v in zip(times[1:], flux[1:]) if isfinite(t) and isfinite(v)]
        if len(samples) < 5:
            continue
        tcb = 2455197.5 + fmean(t for t, _ in samples)
        # IAU 2006 Resolution B3. The fitted ZTF phase uses barycentric dynamical time.
        tdb = tcb - 1.550519768e-8 * (tcb - 2443144.5003725) - 6.55e-5 / 86400
        if 2458119.5 <= tdb < 2458849.5:
            result.append((tdb, fmean(v for _, v in samples)))
    return sorted(result)


def pair(binary, host):
    candidates = visits(host, "host")
    require(candidates, "No usable host visits")
    left, right = [], []
    for t, y in visits(binary, "binary"):
        other = min(candidates, key=lambda p: abs(p[0] - t))
        if abs(other[0] - t) < 1 / 1440:
            left.append((t, y))
            right.append(other)
    require(len(set(left)) == len(set(right)) == len(right) == 27, "Check the Gaia pairs")
    require(len({floor(t + 0.5) for t, _ in left}) == 17, "Check observing dates")
    require(max(abs(a[0] - b[0]) for a, b in zip(left, right)) * 86400 < 1.55, "Check scan times")
    return {"binary": left, "host": right}


def moments(points, frequency):
    angles = [tau * frequency * (t - 2459833) for t, _ in points]
    wave = [87.8889700657 * cos(a) + 55.5401108784 * sin(a) for a in angles]
    flux = [v for _, v in points]
    mx, my = fmean(wave), fmean(flux)
    x, y = [v - mx for v in wave], [v - my for v in flux]
    return fsum(v * v for v in x), fsum(v * v for v in y), fsum(a * b for a, b in zip(x, y))


def delay():
    expected = {"no_delay": 0.000, "circular": 0.904, "omit_2019": 0.915, "two_rates": 0.960}
    rows = read(HERE / "delay.csv")
    require([row["model"] for row in rows] == list(expected), "Check the delay comparisons")
    for row in rows:
        model = row["model"]
        require((int(row["early_n"]), int(row["late_n"])) == (205, 205), model)
        early, late = float(row["early_cpd"]), float(row["late_cpd"])
        require(5.846 <= early <= 5.850 and 5.846 <= late <= 5.850, model)
        change = 86400 / late - 86400 / early
        require(round(change, 3) == expected[model], f"Check the simulated change for {model}")
        print(f"{model}: {change:+.3f} s per simulated cycle")


def timing():
    expected = {
        ("TESS_2022", "2024"): (4, 68468, 55.24, 9.56, 0, 4),
        ("ZTF", "2019"): (2, 2037, 8.38, 59.33, 2, 0),
        ("ZTF", "2022+2024"): (6, 102218, 72.83, 8.78, 0, 6),
    }
    rows = read(HERE / "tess.csv")
    require([(r["phase_source"], r["tess_years"]) for r in rows] == list(expected), "Check TESS comparisons")
    for row in rows:
        key = row["phase_source"], row["tess_years"]
        n = int(row["sectors"])
        require(n > 0 and int(row["ties"]) == 0, f"Check sector counts for {key}")
        early, late = (float(row[f"{rate}_abs_sum_min"]) / n for rate in ("early", "late"))
        observed = (n, int(row["cadences"]), round(early, 2), round(late, 2),
                    int(row["early_closer"]), int(row["late_closer"]))
        require(observed == expected[key], f"Check TESS means and preferences for {key}")
        print(f"TESS {key[1]} with {key[0]} phase: {early:.2f} vs {late:.2f} min")

    models = {"separate": 8.67, "jump": 7.83, "constant": 10.78, "quadratic": 7.24, "continuous": 8.93}
    rows = read(HERE / "models.csv")
    require([r["model"] for r in rows] == list(models), "Check TESS model names")
    for row in rows:
        name = row["model"]
        a, b = int(row["sectors_2019"]), int(row["sectors_2022_2024"])
        require((a, b) == (2, 6), f"Check sector counts for {name}")
        x, y = float(row["abs_sum_2019_min"]), float(row["abs_sum_2022_2024_min"])
        mean = (x + y) / (a + b)
        require(min(x, y) >= 0 and round(mean, 2) == models[name], f"Check mean for {name}")
        lo, hi = float(row["low_min"]), float(row["high_min"])
        require(0 <= lo < mean < hi, f"Check range for {name}")
        print(f"{name}: {mean:.2f} min [{lo:.2f}, {hi:.2f}]")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gaia", nargs=2, type=Path, metavar=("BINARY_CSV", "HOST_CSV"))
    args = parser.parse_args()
    frequency = periods()
    timing()
    delay()
    points = pair(*args.gaia) if args.gaia else None
    rows = read(HERE / "gaia.csv")
    require([r["source"] for r in rows] == list(SOURCES), "Check the two Gaia sources")
    for row in rows:
        name = row["source"]
        require((int(row["pairs"]), int(row["days"])) == (27, 17), "Check Gaia sample size")
        xx, yy, xy = (float(row[k]) for k in ("wave_ss", "flux_ss", "wave_flux"))
        if points:
            actual = moments(points[name], frequency)
            require(all(isclose(a, b, rel_tol=1e-6) for a, b in zip(actual, (xx, yy, xy))),
                    f"ESA measurements disagree with {name} aggregates")
        require(xx > 0 and yy > 0, "Check centered sums of squares")
        r = xy / sqrt(xx * yy)
        require(round(r, 3) == {"binary": 0.893, "host": -0.209}[name], f"Check {name} correlation")
        lo, hi = float(row["r_low"]), float(row["r_high"])
        require(-1 <= lo < r < hi <= 1, f"Check {name} range")
        print(f"Gaia {name}: r = {r:+.3f} [{lo:+.3f}, {hi:+.3f}]")


if __name__ == "__main__":
    main()
