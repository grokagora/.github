"""Look for excess flux relative to earlier observations of the 2025 fields."""

import numpy as np

from frames import SHIFTS, october_shift
from model import Model, ids_for
from motion import grid

ZERO = np.zeros(2)
CENTERS = grid(1.2, 24)


def compare(label, source, refs, nominal=ZERO):
    ids = ids_for(source + refs)
    if ids[0] != 0:
        raise ValueError(f"{label}: missing target")
    change = Model(source, refs, ids)
    old = Model(refs, [], ids, subtract=False)
    new = Model(source, [], ids, subtract=False)
    rate = ZERO[None, :]
    scores, xy = change.grid(change.maps, rate, CENTERS + nominal)
    old_score, old_pos = old.grid(old.maps, rate, CENTERS + nominal)
    new_score, new_pos = new.grid(new.maps, rate, CENTERS + nominal)
    for i, k in enumerate(ids):
        delta = xy[0, i] - nominal
        exact, _ = change.score(change.maps[i], nominal, ZERO)
        _, excess = change.score(change.maps[i], xy[0, i], ZERO)
        _, before = old.score(old.maps[i], xy[0, i], ZERO)
        _, after = new.score(new.maps[i], xy[0, i], ZERO)
        yield dict(sample=label, east=SHIFTS[k, 0], north=SHIFTS[k, 1],
                   exact=exact, peak=scores[0, i], offset_e=delta[0], offset_n=delta[1],
                   change=excess, old_flux=before, new_flux=after,
                   old_peak=old_score[0, i], old_e=old_pos[0, i, 0]-nominal[0],
                   old_n=old_pos[0, i, 1]-nominal[1], new_peak=new_score[0, i],
                   new_e=new_pos[0, i, 0]-nominal[0], new_n=new_pos[0, i, 1]-nominal[1],
                   match=int(scores[0, i] >= 5 and np.linalg.norm(delta) <= 0.75))


def contrast_test(sets):
    for date, data in zip(["sep", "oct"], sets):
        band = "i" if date == "sep" else "r"
        sources = [f for f in data if f.band == band and f.source]
        refs = [f for f in data if f.band == band and not f.source]
        yield from compare(f"{date}_{band}", sources, [f for f in refs if not f.name.startswith("ps1")])
        yield from compare(f"{date}_{band}_ps1", sources, [f for f in refs if f.name.startswith("ps1")])
    oct_data = sets[-1]
    for band in ("g", "i"):
        targets = [f for f in oct_data if f.band == band and not f.name.startswith("ps1")]
        ps1 = [f for f in oct_data if f.name == f"ps1-{band}"]
        # October's g frame precedes the r frame used as the field center.
        nominal = october_shift() if band == "g" else ZERO
        yield from compare(f"oct_{band}_ps1", targets, ps1, nominal)
