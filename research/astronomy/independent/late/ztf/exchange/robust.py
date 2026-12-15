"""Check date sensitivity, two-year transfer and PSF-matched exchanges."""

import argparse
import runpy

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

from run import BASE, GRID, HERE, NOMINAL, SEARCH, TARGET, evaluate, pairs, score, write

CAL = runpy.run_path(str(HERE.parent / "sensitivity/run.py"))
OTHER = np.arange(len(GRID)) != TARGET


def stats(raw):
    eligible = (np.isfinite(raw).mean(axis=1) >= 0.95) & np.isfinite(raw[:, NOMINAL])
    control = eligible & OTHER
    if not eligible[TARGET] or control.sum() < 72:
        raise ValueError(f"Only {control.sum()} controls")
    median, scale = BASE["location_scale"](raw[control, NOMINAL])
    z = (raw - median)/scale
    best = np.argmax(np.where(np.isfinite(z), z, -np.inf), axis=1)
    peak = z[np.arange(len(GRID)), best]
    return z, best, peak, control, median, scale


def subset(raw):
    z, best, peak, control, _, _ = stats(raw)
    nominal = z[:, NOMINAL]
    return [int(control.sum()), nominal[TARGET], np.sum(nominal[control] >= nominal[TARGET]),
            *SEARCH[best[TARGET]], peak[TARGET], np.sum(peak[control] >= peak[TARGET])]


def date_tests(selected, years, check):
    weights = np.array([p[0] for p in selected])
    values = np.stack([evaluate(p) for p in selected])
    dates = np.array([[p[1]["stamp"][:8], p[2]["stamp"][:8]] for p in selected])
    dropped = []
    for day in np.unique(dates):
        keep = (dates != day).all(axis=1)
        dropped.append([day, keep.sum(), *subset(score(values[keep], weights[keep]))])
    write("dates.csv", "omitted pairs controls fixed fixed_rivals a b peak peak_rivals", dropped, check)
    transfer = []
    for year in sorted(set(years)):
        test = years == year
        _, best, _, train_ok, _, _ = stats(score(values[~test], weights[~test]))
        z, _, _, test_ok, _, _ = stats(score(values[test], weights[test]))
        held = z[np.arange(len(GRID)), best]
        ok = train_ok & test_ok & np.isfinite(held)
        transfer.append([year, test.sum(), *SEARCH[best[TARGET]], ok.sum(), held[TARGET],
                         np.sum(held[ok] >= held[TARGET])])
    write("transfer.csv", "year pairs a b controls heldout rivals", transfer, check)


class Photometry:
    def __init__(self, row, coords, variance):
        frame = BASE["Frame"](row)
        self.width = frame.width
        self.valid = np.isfinite(frame.data)
        self.pixels = frame.plate.all_world2pix(coords.reshape(-1, 2), 0).reshape(coords.shape)
        flux = CAL["calibration"](row)[0][np.flatnonzero(CAL["MAG"] == 22.5)[0]]
        # Common PSF variance after the cross-convolution and matched filter.
        final = 2*variance/frame.scale**2
        self.norm = 2 * np.pi * final / (flux * (1-1/16))
        self.kernels = []
        for factor in (1, 16):
            width = np.sqrt(factor*final - self.width**2)
            weight = gaussian_filter(self.valid.astype(float), width, mode="constant")
            self.kernels.append((width, weight))
        self.image = self.filter(frame.data)
        self.flux = flux

    def filter(self, data):
        values = np.where(self.valid, data, 0)
        output = np.zeros_like(values)
        for sign, (width, weight) in zip((1, -1), self.kernels, strict=True):
            output += sign * gaussian_filter(values, width, mode="constant") / weight.clip(1e-12)
        return output * self.norm

    def sample(self):
        coords = np.moveaxis(self.pixels[..., ::-1], -1, 0)
        result = map_coordinates(self.image, coords, order=3, cval=np.nan)
        for _, weight in self.kernels:
            support = map_coordinates(weight, coords, order=1, cval=0)
            result[support < 0.95] = np.nan
        return result

    def inject(self):
        # The filter is linear at fixed masks and fixed calibration. Only the added
        # point-source contribution has to be convolved for each separate injection.
        y, x = np.indices(self.valid.shape)
        responses = np.zeros((len(GRID), 2, 2))
        for i in np.flatnonzero(OTHER):
            pixels = self.pixels[i, NOMINAL]
            for k, (cx, cy) in enumerate(pixels):
                g = np.exp(-((x-cx)**2+(y-cy)**2)/(2*self.width**2))
                image = self.filter(self.flux * g / g.sum())
                responses[i,k] = map_coordinates(image, pixels[:, ::-1].T, order=3)
        return responses


def calibrated(pair):
    _, a, b, center, scale, d = pair
    delta = SEARCH @ np.array([d, [-d[1], d[0]]])
    coords = center + (GRID[:, None, None] + np.array([-0.5, 0.5])[:, None]*delta[:, None])/scale
    variance = sum((float(r["seeing"])/2.355)**2 for r in (a, b))
    left, right = [Photometry(r, coords, variance) for r in (a, b)]
    diff = left.sample() - right.sample()
    exchange = diff[..., 0] - diff[..., 1]
    sigma = BASE["location_scale"](exchange[OTHER, NOMINAL])[1]
    da, db = left.inject(), right.inject()
    injected = []
    for i, j in [(0, 0), (1, 1), (0, 1)]:
        change = da[:, i] - db[:, j]
        injected.append(exchange[:, NOMINAL] + change[:, 0] - change[:, 1])
    return exchange, sigma, np.stack(injected), diff[:, NOMINAL] * [1, -1]


def combine(x, w):
    shape = (-1,) + (1,)*(x.ndim-1)
    sensitivity = w.reshape(shape)
    return score((x*sensitivity).clip(-4, 4)/sensitivity, w*w)


def photometry(selected, years, check):
    x, sigma, injected, ends = map(np.stack, zip(*(calibrated(p) for p in selected), strict=True))
    w = 1/sigma
    raw = combine(x, w)
    z, best, peak, controls, median, scale = stats(raw)
    print("calibrated", subset(raw), flush=True)
    fixed = z[:, NOMINAL]
    synthetic = (combine(injected,w) - median) / scale
    end = combine(ends,w)
    write("calibrated.csv", "east north valid first second nominal a b peak static_a static_b moving",
          ([*xy, int(controls[i] or i==TARGET), *end[i], fixed[i], *SEARCH[best[i]], peak[i],
            *(synthetic[:, i] if i!=TARGET else [""]*3)] for i, xy in enumerate(GRID)), check)
    write("noise.csv", "first last sigma first_signal second_signal",
          ([a["expid"], b["expid"], sigma[i], *ends[i, TARGET]]
           for i, (_, a, b, *_) in enumerate(selected)), check)
    report = []
    for name in [*sorted(set(years)), "all"]:
        ix = np.ones(len(selected), dtype=bool) if name=="all" else years == name
        report.append([name, ix.sum(), *combine(ends[ix], w[ix])[TARGET],
                       combine(x[ix,:,NOMINAL], w[ix])[TARGET]])
    write("annual.csv", "year pairs first second raw", report, check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    selected = list(pairs())
    years = np.array([p[1]["year"] for p in selected])
    date_tests(selected, years, args.check)
    photometry(selected, years, args.check)
