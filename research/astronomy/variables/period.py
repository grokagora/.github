"""Find coherent dimming in otherwise stable red light curves."""
import csv
import sys
from pathlib import Path

import numpy as np
from astropy.timeseries import LombScargle
from scipy.signal import find_peaks
from scipy.optimize import minimize_scalar

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from scan import lightcurves


def trial(t, dim):
    freq = np.arange(.02, 4., 1 / (10 * np.ptp(t)))
    power = LombScargle(t, dim.astype(float)).power(freq, method="fast", assume_regular_frequency=True)
    peaks, _ = find_peaks(power, distance=10)
    peaks = peaks[np.argsort(power[peaks])[::-1][:24]]
    n_dim = dim.sum()
    time = t - np.median(t)

    def vector(f):
        return np.mean(np.exp(2j * np.pi * f * time[dim]))

    options = []
    for i in peaks:
        radius = .14 / np.ptp(t)
        f = minimize_scalar(lambda x: -abs(vector(x)), bounds=(freq[i] - radius, freq[i] + radius),
                            method="bounded", options={"xatol": 1.e-11}).x
        c = vector(f)
        center = np.angle(c) / (2 * np.pi)
        phase = abs((time * f - center + .5) % 1 - .5)
        for width in (.005, .01, .02, .04, .08):
            mask = phase <= width
            count = np.count_nonzero(mask & dim)
            total = mask.sum()
            if not total:
                continue
            merit = count**2 / (total * n_dim)
            options.append((merit, 1/f, n_dim, count, total, width, np.median(t) + center / f, abs(c)))
    return sorted(options, reverse=True)


if __name__ == "__main__":
    table = csv.writer(sys.stdout, lineterminator="\n")
    table.writerow("oid clean dim_nights merit spacing_days dim in_window total_in_window phase_halfwidth hmjd concentration".split())
    for oid, t, mag in lightcurves():
        d = mag - np.median(mag)
        dim = d > max(.075, 1.4826 * 4.5 * np.median(abs(d)))
        nights = len(set(t[dim].astype(int)))
        result = trial(t, dim) if nights >= 7 else []
        values = [f"{v:.7f}" for v in result[0]] if result else [""] * 8
        table.writerow([oid, len(t), nights, *values])
