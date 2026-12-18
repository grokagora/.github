"""Audit individual ten-minute estimates and two randomized controls."""

import argparse
import hashlib
from datetime import datetime, timedelta

import numpy as np
from raw import HERE, fetch
from receivers import read, save
from sampling import samples


def median(blocks, ix):
    values = blocks[ix]
    ok = np.isfinite(values).sum(axis=1) >= 30
    result = np.full(len(values), np.nan)
    result[ok] = np.nanmedian(values[ok], axis=1)
    return result


def trials(rows, offset, station="S15"):
    rng = np.random.default_rng(20261218)
    grid = np.arange(2160)
    for r in rows:
        if int(r["offset_d"]) != offset or not r["p50"]:
            continue
        center = datetime.fromisoformat(r["utc"]) + timedelta(days=offset)
        path = fetch(center, station)
        if hashlib.sha256(path.read_bytes()).hexdigest() != r["sha256"]:
            raise ValueError(f"{path.name} changed")
        a = samples(center, path, station)
        ref = np.nanmedian(a)
        if abs(ref - float(r["p50"])) > 1e-8:
            raise ValueError("Reference changed")
        contiguous = grid.reshape(36, 60)
        spread = 36 * np.arange(60) + np.arange(36)[:, None]
        random = rng.permutation(grid).reshape(36, 60)
        jitter = 36 * np.arange(60) + rng.permuted(
            np.broadcast_to(np.arange(36)[:, None], (36, 60)), axis=0
        )
        data = np.column_stack([median(a, ix) for ix in (contiguous, spread, random, jitter)])
        residual = abs(np.log(data / ref))
        matched = residual[np.isfinite(residual[:, :2]).all(1)]
        for col, method in enumerate(("contiguous50", "spread50")):
            if abs(np.median(matched[:, col]) - float(r[method])) > 1e-8:
                raise ValueError(f"{method} error changed")
        yield residual


def summary(rows, station="S15", offsets=(-1, 1)):
    for offset in offsets:
        results = list(trials(rows, offset, station))
        for label, j in (("contiguous", 0), ("random", 2), ("jitter", 3)):
            paired = []
            for a in results:
                ok = np.isfinite(a[:, [j, 1]]).all(1)
                paired.append(a[ok][:, [j, 1]])
            b = np.vstack(paired)
            wins = (b[:, 1] < b[:, 0]).sum()
            ties = (b[:, 1] == b[:, 0]).sum()
            group = sum(np.median(v[:, 1]) < np.median(v[:, 0]) for v in paired)
            yield [
                offset,
                label,
                len(b),
                wins,
                ties,
                len(paired),
                group,
                *np.round(np.median(b, axis=0), 7),
            ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    save(
        "singles.csv",
        [
            "offset_d",
            "control",
            "pairs",
            "spread_wins",
            "ties",
            "windows",
            "spread_window_wins",
            "control_error",
            "spread_error",
        ],
        list(summary(read(HERE / "sampling.csv"))),
        parser.parse_args().check,
    )
