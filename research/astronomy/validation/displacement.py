"""Stress-test the proposed October pair against alternative sky positions."""

from itertools import product

import numpy as np
from scipy.linalg import solve_triangular
from scipy.optimize import least_squares


def position_jacobian(error, state):
    cols = []
    for step in np.diag(state * 1e-5):
        d = error(state + step) - error(state - step)
        cols.append(d.ravel() / (2 * step.sum()))
    return np.column_stack(cols)


def compare(orbit, tracklet_error, shared):
    rows = orbit.original(False)
    july, first, second = orbit.decam("c023/matches.csv", "ra", "dec")
    sample = rows + [first, second, july, *orbit.G37]
    error, sigma = orbit.model(sample, planets=True)
    sigma[-3:] = [0.088, tracklet_error, tracklet_error]
    nights = np.floor([row[1] for row in sample])
    common = np.equal.outer(nights, nights)
    noise = np.kron(np.diag(sigma**2) + shared**2 * common, np.eye(2))
    n = len(rows)

    def estimate(count, start, shift=None):
        chol = np.linalg.cholesky(noise[:2*count, :2*count])

        def whiten(s):
            delta = error(s)[:count]
            if shift is not None:
                delta[n:n+2] -= shift
            return solve_triangular(chol, delta.ravel(), lower=True)

        fit = least_squares(whiten, start, jac="3-point", diff_step=1e-5, x_scale="jac", xtol=1e-12)
        if not fit.success:
            raise RuntimeError(fit.message)
        return fit

    initial = estimate(n, orbit.SEED)
    exact = estimate(n + 2, initial.x)
    # Project all five test positions together to retain correlations across epochs.
    design = position_jacobian(error, initial.x)[2*n:]
    mapping = design @ np.linalg.pinv(initial.jac)
    sky = mapping @ mapping.T
    total = sky + noise[2*n:, 2*n:]
    gain = np.linalg.solve(total[:4, :4], total[:4, 4:]).T
    conditional = total[4:, 4:] - gain @ total[:4, 4:]
    observed = error(initial.x)[n:].ravel()
    october, held = observed[:4], observed[4:]
    prediction = held - gain @ october
    reference = error(exact.x)[n+2:].ravel()
    difference = np.max(np.abs(prediction - reference))

    midpoint = np.tile(np.eye(2), (1, 2)) / 2
    values, vectors = np.linalg.eigh(midpoint @ sky[:4, :4] @ midpoint.T)
    grid = np.array(list(product(range(-30, 31), repeat=2))) / 10
    offsets = (grid * np.sqrt(values)) @ vectors.T
    shifts = np.tile(offsets + midpoint @ october, (1, 2))
    alternatives = prediction + shifts @ gain.T
    residuals = np.vstack([prediction, alternatives])
    chol = np.linalg.cholesky(conditional)
    whitened = solve_triangular(chol, residuals.T, lower=True)
    scores = np.sum(whitened**2, axis=0)
    count = np.count_nonzero(scores[1:] <= scores[0])
    # The finite grid can miss an entire ellipse of better-fitting offsets.
    slope = solve_triangular(chol, gain @ np.tile(np.eye(2), (2, 1)), lower=True)
    shift, _, _, singular = np.linalg.lstsq(slope, -whitened[:, 0], rcond=None)
    widths = np.linalg.norm(slope @ shift) / singular
    best = np.linalg.norm(whitened[:, 0] + slope @ shift)**2
    def refit_score(offset):
        fitted = estimate(n + 2, exact.x, offset)
        delta = error(fitted.x)[n+2:].ravel()
        return delta @ np.linalg.solve(conditional, delta)

    grid_best = shifts[np.argmin(scores[1:]), :2]
    return (tracklet_error, shared, scores[0], count, scores[1:].min(), difference,
            best, *shift, *widths, refit_score(None), refit_score(grid_best), refit_score(shift))
