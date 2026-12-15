"""Profile a common sky out of a burst of calibrated images in Fourier space."""

import numpy as np
from scipy import fft
from scipy.ndimage import map_coordinates, spline_filter
from scipy.sparse import csr_matrix

from frames import N, PIXEL, RAD


def sample(maps, xy):
    coords = np.asarray(xy).T[::-1] / PIXEL + N // 2
    return np.array([map_coordinates(m, c[:, None], order=3, prefilter=False)[0]
                     for m, c in zip(maps, coords.T)])


def interpolation(xy):
    # Uniform cubic B-spline coefficients for sampling all comparison fields at once.
    uv = xy / PIXEL + N // 2
    lower = np.floor(uv).astype(int)
    t = uv - lower
    weights = np.stack(((1-t)**3, 4-6*t**2+3*t**3, 1+3*t+3*t**2-3*t**3, t**3), axis=2) / 6
    cols = lower[..., None] + np.arange(-1, 3)
    if cols.min() < 0 or cols.max() >= N:
        raise ValueError("Sampling point outside image")
    index = cols[:, 0, None, :] + N * cols[:, 1, :, None]
    w = weights[:, 0, None, :] * weights[:, 1, :, None]
    return csr_matrix((w.ravel(), index.ravel(), np.arange(len(uv)+1)*16), shape=(len(uv), N*N))


def ids_for(frames):
    present = np.array([np.isfinite(f.pixels[:, 0, 0]) for f in frames])
    return np.flatnonzero(present.all(axis=0))


def response(psf, xy):
    freq = fft.fftfreq(N, d=PIXEL)
    phase = xy[:, 0, None, None] * freq[None, None, :] + xy[:, 1, None, None] * freq[None, :, None]
    return psf * np.exp(-2j * np.pi * phase)


def coefficients(a):
    return np.stack([spline_filter(m, order=3) for m in a])


class Model:
    def __init__(self, source, refs, ids, subtract=True):
        self.ids = ids
        frames = source + refs
        times = np.array([f.mjd for f in source])
        self.t = (times - (times[0] + times[-1]) / 2) * 24
        templates = np.array([fft.fft2(fft.ifftshift(f.psf)) * (f.throughput / f.noise)
                              for f in frames])
        templates[:, 0, 0] = 0
        power = np.abs(templates)**2
        total = power.sum(axis=0)
        inv = np.zeros_like(total)
        if subtract:
            np.divide(1, total, out=inv, where=total > 0)
        power = power[:len(source)]
        self.psf = templates[:len(source)]
        self.factor = power * inv
        self.norm0 = np.sum(power * (1 - self.factor)) / N**2
        a, b = np.triu_indices(len(source), 1)
        self.dt = self.t[b] - self.t[a]
        if len(a):
            cross = power[a] * self.factor[b]
            self.cross = coefficients(fft.fftshift(fft.ifft2(cross).real, axes=(-2, -1)))
        self.maps = self._maps(frames, templates)

    def _maps(self, frames, templates):
        trim = np.clip((7.9 - RAD) / 1.8, 0, 1)
        maps, sky = [], np.zeros((len(self.ids), N, N), complex)
        for i, f in enumerate(frames):
            stamps = f.pixels[self.ids]
            if not np.isfinite(stamps).all():
                raise ValueError(f"{f.name} has an incomplete stamp")
            stamps -= np.median(stamps, axis=(1, 2))[:, None, None]
            values = fft.fft2(stamps * trim / f.noise) * templates[i].conj()
            sky += values
            if i < len(self.t):
                maps.append(values)
        return np.stack([coefficients(fft.ifft2(m - q * sky).real) for m, q in zip(maps, self.factor)],
                        axis=1)

    def inject(self, rate, flux):
        offsets = self.t[:, None] * rate
        projected = response(self.psf, offsets) * self.psf.conj()
        projected -= self.factor * projected.sum(axis=0)
        return coefficients(fft.fftshift(fft.ifft2(projected).real, axes=(-2, -1))) * flux

    def norm(self, rate):
        if not len(self.dt):
            return self.norm0
        x = self.dt[:, None] * rate
        return self.norm0 - 2 * sample(self.cross, x).sum()

    def score(self, maps, xy, rate):
        norm = self.norm(rate)
        if norm <= 1e-10:
            return 0., 0.
        numerator = sample(maps, xy + self.t[:, None] * rate).sum()
        return numerator / np.sqrt(norm), numerator / norm

    def grid(self, maps, velocity, centers):
        n = len(velocity)
        norm = np.full(n, self.norm0)
        for i, dt in enumerate(self.dt):
            norm -= 2 * (interpolation(dt * velocity) @ self.cross[i].ravel())
        scores = np.zeros((n * len(centers), len(maps)))
        for i, dt in enumerate(self.t):
            xy = (dt * velocity[:, None, :] + centers[None, :, :]).reshape(-1, 2)
            scores += interpolation(xy) @ maps[:, i].reshape(len(maps), -1).T
        scores = scores.reshape(n, len(centers), -1)
        scores[norm < 1e-10] = 0
        scores /= np.sqrt(np.maximum(norm, 1e-10))[:, None, None]
        ix = np.argmax(scores, axis=1)
        best = np.take_along_axis(scores, ix[:, None, :], axis=1)[:, 0]
        return best, centers[ix]
