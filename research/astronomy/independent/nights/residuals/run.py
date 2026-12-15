"""Post-hoc orbit sensitivity to the September and October 2025 C024 nightly means."""

import argparse
import csv
import io
import runpy
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
DATES = ("2025-09-30", "2025-10-27")


def read(name):
    with (HERE.parent / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def measurements():
    predictions = {r["expnum"]: r for r in read("predictions.csv")}
    registered = read("registration/astrometry.csv")
    for date, expected in zip(DATES, (1, 2), strict=True):
        group = [r for r in registered if r["utc_mid"].startswith(date)]
        if len(group) != expected or any(r["flag"] != "measured" for r in group):
            raise ValueError(f"Unexpected calibrated positions for {date}")
        weight = [2 / (float(r["err_e_as"])**2 + float(r["err_n_as"])**2) for r in group]
        rows = [[float(predictions[r["expnum"]]["mjd_mid"]), float(r["ra_deg"]), float(r["dec_deg"])]
                for r in group]
        yield ("W84", *np.average(rows, axis=0, weights=weight), 0.20)


def estimate(orbit, rows, seed, nightly, shared, omit):
    residual, sigma = orbit.model(rows, planets=True)
    sigma[-2:] = nightly
    times = np.array([r[1] for r in rows])
    sites = np.array([r[0] for r in rows])
    pair = (sites[:, None] == sites) & (np.floor(times[:, None]) == np.floor(times))
    history = np.arange(len(rows)) < len(rows)-2
    # A common astrometric error per site and UTC night can survive multiple exposures.
    noise = np.diag(sigma**2) + shared**2 * (pair & history[:, None] & history)
    usable = (sites != omit) & history

    def solve(extra):
        use = usable.copy()
        if extra is not None:
            use[extra - 2] = True
        cholesky = np.linalg.cholesky(noise[np.ix_(use, use)])

        def objective(x):
            return np.linalg.solve(cholesky, residual(x)[use]).ravel()

        fit = least_squares(objective, seed, jac="3-point", x_scale="jac",
                            diff_step=1e-5, xtol=1e-12)
        if not fit.success:
            raise RuntimeError(fit.message)
        covariance = np.linalg.inv(fit.jac.T @ fit.jac)
        variations = []
        for step in np.diag(fit.x * 1e-5):
            delta = residual(fit.x + step) - residual(fit.x - step)
            variations.append(delta[-2:].ravel() / (2 * step.sum()))
        jac = np.stack(variations, axis=1)
        return -residual(fit.x)[-2:].ravel(), jac @ covariance @ jac.T + nightly**2 * np.eye(4)

    return solve


def assess(name, solve):
    offsets, covariance = solve(None)
    distance = np.sqrt(offsets @ np.linalg.solve(covariance, offsets))
    contrast = np.array([0, -1, 0, 1])
    difference = contrast @ offsets
    error = np.sqrt(contrast @ covariance @ contrast)
    corr = covariance[1, 3] / np.sqrt(covariance[1, 1] * covariance[3, 3])
    # Orient the short axis toward positive declination on both nights.
    normals = np.zeros((2, 4))
    for i in range(2):
        section = slice(2*i, 2*i+2)
        short = np.linalg.eigh(covariance[section, section]).eigenvectors[:, 0]
        normals[i, section] = short * np.sign(short[1])
    common = normals.mean(axis=0)
    summary = [name, distance, corr, difference, error, common @ offsets,
               np.sqrt(common @ covariance @ common)]
    tests = []
    for i, date in enumerate(DATES):
        section = slice(2*i, 2*i+2)
        for included in (None, 1-i):
            obs, matrix = (offsets, covariance) if included is None else solve(included)
            delta = obs[section]
            var = matrix[section, section]
            score = np.sqrt(delta @ np.linalg.solve(var, delta))
            if included is not None:
                other = slice(2*included, 2*included+2)
                linear = offsets[section] - covariance[section, other] @ np.linalg.solve(
                    covariance[other, other], offsets[other])
                np.testing.assert_allclose(delta, linear, rtol=0, atol=0.001)
            normal = normals[i, section]
            tests.append([name, date, "neither" if included is None else DATES[included],
                          *delta, np.linalg.norm(delta), *np.sqrt(np.diag(var)), score,
                          normal @ delta, np.sqrt(normal @ var @ normal)])
    return summary, tests


def write(name, header, rows, check):
    path = HERE / name
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(header.split())
    for row in rows:
        table.writerow([f"{v:.7f}" if isinstance(v, float) else v for v in row])
    if not check:
        path.write_text(out.getvalue())
        return
    with path.open(newline="") as stream:
        saved = list(csv.reader(stream))
    actual = list(csv.reader(io.StringIO(out.getvalue())))
    for before, after in zip(saved, actual, strict=True):
        if before == after:
            continue
        labels = 3 if name == "holdouts.csv" else 1
        if before[:labels] != after[:labels]:
            raise ValueError(f"{name} rows differ")
        np.testing.assert_allclose(np.array(before[labels:], float), np.array(after[labels:], float),
                                   rtol=0, atol=1e-4)
    print("Verified", name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    orbit, original, seed = runpy.run_path(str(HERE.parent / "forecast.py"))["solution"]()
    extra = list(measurements())
    summaries, tests = [], []
    for name, nightly, shared, omit in [
        ("nominal", 0.20, 0., ""), ("tight", 0.10, 0., ""), ("loose", 0.40, 0., ""),
        ("shared", 0.20, 0.10, ""), ("omit_t09", 0.20, 0., "T09"),
    ]:
        solve = estimate(orbit, original + extra, seed.x, nightly, shared, omit)
        summary, rows = assess(name, solve)
        summaries.append(summary)
        tests.extend(rows)
        print(name, "north residuals", np.round([r[4] for r in rows], 4), flush=True)
    write("means.csv", "date mjd_utc ra_deg dec_deg sigma_as",
          [[d, *r[1:]] for d, r in zip(DATES, extra, strict=True)], args.check)
    write("joint.csv", "model distance_4d north_correlation delta_north delta_north_sigma "
          "mean_across mean_across_sigma", summaries, args.check)
    write("holdouts.csv", "model held_out added east north radial sigma_e sigma_n distance_2d "
          "across sigma_across", tests, args.check)


if __name__ == "__main__":
    main()
