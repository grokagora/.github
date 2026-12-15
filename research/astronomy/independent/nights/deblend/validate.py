"""Numerical checks with known stars and a moving point source."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blend import fit
from frames import Frame, N, PIXEL
from model import Model

ZERO = np.zeros(2)


def simulated(k, moving, stars):
    y, x = np.indices((N, N)) - N//2
    radius = np.hypot(y, x)
    psf = np.exp(-0.5 * (radius / (1.4 + 0.3*k))**2) * (radius <= 8)
    psf /= psf.sum()
    amplitude = 40 + 140 * k
    image = np.full((N, N), 20 + k, float)
    image += amplitude * stars * np.roll(psf, (2, -3), (0, 1))
    image += amplitude * moving * np.roll(psf, (1 - 2*k, 4*k - 2), (0, 1))
    return Frame(str(k), "r", k / 24, k < 2, amplitude, 2+k, 0., {}, psf, image[None])


def check():
    ids = np.array([0])
    science = [simulated(i, 0.7, 8.) for i in range(2)]
    ref = simulated(2, 0., 8.)
    model = Model(science, [ref], ids)
    velocity = np.array([4, -2]) * PIXEL
    zero = Model([simulated(i, 0., 8.) for i in range(2)], [ref], ids)
    np.testing.assert_allclose(zero.maps, 0, atol=1e-10)
    np.testing.assert_allclose(model.maps[0], model.inject(velocity, 0.7), atol=1e-10)
    score, amplitude = model.score(model.maps[0], ZERO, velocity)
    np.testing.assert_allclose(amplitude, 0.7, atol=1e-10)
    np.testing.assert_allclose(score, np.sqrt(model.norm(velocity))*0.7, atol=1e-10)
    grid, _ = model.grid(model.maps, velocity[None, :], ZERO[None, :])
    np.testing.assert_allclose(grid[0, 0], score, atol=1e-10)
    only = Model(science, [], ids)
    np.testing.assert_allclose(only.norm(ZERO), 0, atol=1e-10)
    np.testing.assert_allclose(only.score(only.maps[0], ZERO, velocity)[1], 0.7, atol=1e-10)
    _, extra, old, _ = fit(science[0], 0., np.array([-3, 2])*PIXEL, np.array([-2, 1])*PIXEL)
    np.testing.assert_allclose([extra, old], [0.7, 8], atol=1e-10)
    print("Fixed stars cancel. The moving-source flux and both blended fluxes are recovered.")


if __name__ == "__main__":
    check()
