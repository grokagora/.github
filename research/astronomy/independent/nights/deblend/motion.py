"""Fit a shared angular velocity with separate centers and brightnesses for two nights."""

import numpy as np

from frames import SHIFTS
from model import Model, ids_for


def grid(limit, steps):
    axis = np.linspace(-limit, limit, 2 * steps + 1)
    return np.stack(np.meshgrid(axis, axis), axis=-1).reshape(-1, 2)


def best(models, data, rates, positions):
    fits = [m.grid(d, rates, x) for m, d, x in zip(models, data, positions)]
    means = np.stack([fit[0] for fit in fits], axis=-1)
    xy = np.stack([fit[1] for fit in fits], axis=-2)
    k = np.argmax((np.maximum(means, 0)**2).sum(axis=-1), axis=0)
    index = k, np.arange(len(k))
    return rates[k], xy[index], means[index]


def optimize(models, data, stationary=False):
    rates = np.zeros((1, 2)) if stationary else grid(6, 12)
    coarse, xy, _ = best(models, data, rates, [grid(1.2, 6)] * 2)
    refined = []
    for i, velocity in enumerate(coarse):
        candidates = rates if stationary else np.clip(velocity + grid(0.5, 4), -6, 6)
        positions = [np.clip(center + grid(0.2, 4), -1.2, 1.2) for center in xy[i]]
        fit = best(models, [d[i:i+1] for d in data], candidates, positions)
        refined.append([z[0] for z in fit])
    return [np.stack(parts) for parts in zip(*refined)]


def measure(models, ids, predicted, label, flux=0., selection=slice(None)):
    maps = [m.maps[selection] for m in models]
    if flux:
        maps = [d + m.inject(rate, flux) for m, d, rate in zip(models, maps, predicted)]
    velocity, xy, score = optimize(models, maps)
    _, fixed, static = optimize(models, maps, stationary=True)
    improvement = np.maximum(0, score)**2 - np.maximum(0, static)**2
    displacement = np.linalg.norm(velocity - predicted.mean(axis=0), axis=1)
    offsets = np.linalg.norm(xy, axis=2)
    for i, k in enumerate(ids):
        row = dict(sample=label, east=SHIFTS[k, 0], north=SHIFTS[k, 1],
                   v_e=velocity[i, 0], v_n=velocity[i, 1], rate_error=displacement[i])
        for j, (m, d, rate) in enumerate(zip(models, maps, predicted)):
            row[f"exact{j+1}"] = m.score(d[i], np.zeros(2), rate)[0]
            row[f"moving{j+1}"] = score[i, j]
            row[f"stationary{j+1}"] = static[i, j]
            row[f"delta{j+1}"] = improvement[i, j]
            for t, center in [("fit", xy[i, j]), ("fixed", fixed[i, j])]:
                row[f"{t}{j+1}_e"], row[f"{t}{j+1}_n"] = center
        row["delta"] = improvement[i].sum()
        row["match"] = int(row["delta"] >= 16 and improvement[i].min() > 0
                           and offsets[i].max() <= 0.75 and displacement[i] <= 1)
        yield row


def velocity_test(sets):
    predicted = np.stack([rate for rate, _ in sets])
    frames = [[f for f in data if not f.name.startswith("ps1")] for _, data in sets]
    sources = [[f for f in group if f.source] for group in frames]
    refs = [[f for f in group if not f.source] for group in frames]
    ids = ids_for(frames[0] + frames[1])
    if ids[0] != 0:
        raise ValueError("Missing target")
    print("Predictions", predicted, "control count", len(ids)-1, flush=True)
    models = [Model(s, r, ids) for s, r in zip(sources, refs)]
    yield from measure(models, ids, predicted, "primary")
    self_only = [Model(s, [], ids) for s in sources]
    yield from measure(self_only, ids, predicted, "burst_only")
    ps1 = [[f for f in data if f.name.startswith("ps1")] for _, data in sets]
    stacks = [Model(s, r, ids) for s, r in zip(sources, ps1)]
    yield from measure(stacks, ids, predicted, "ps1")
    # Use evenly spaced entries in the lexicographically ordered control grid.
    ix = np.linspace(1, len(ids)-1, 24).round().astype(int)
    for mag in (22.5, 23.):
        flux = 10 ** (0.4 * (22.5 - mag))
        yield from measure(models, ids[ix], predicted, f"inject_{mag:.1f}", flux, ix)
