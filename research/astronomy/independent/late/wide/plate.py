"""Check the OGS plate solution with a disjoint set of Gaia stars."""

import csv
import io
import sys

import numpy as np
from astropy.io import fits
from scipy.spatial import cKDTree

from measure import HERE, RAW, initial, peaks, project, smooth, stars


def check(row):
    data, h = fits.getdata(RAW / row["image"], header=True)
    center = [h["RA"], h["DEC"]]
    sky = stars(row, center)
    train, test = sky[::2], sky[1::2]
    xy = peaks(smooth(data.astype(float), h))
    tree = cKDTree(xy)
    guess = initial(h, train, xy)
    target = project(np.array([row["ra_deg"], row["dec_deg"]], float), center)
    predicted = []
    for order in [1, 2]:
        design = np.column_stack((np.ones(len(train)), train))
        test_design = np.column_stack((np.ones(len(test)), test))
        point = np.r_[1, target]
        if order == 2:
            design = np.column_stack((design, train**2, train.prod(axis=1)))
            test_design = np.column_stack((test_design, test**2, test.prod(axis=1)))
            point = np.r_[point, target**2, target.prod()]
        for radius in (12, 6, 3, 1.5):
            dist, idx = tree.query(guess)
            mask = dist < radius
            coef = np.linalg.lstsq(design[mask], xy[idx[mask]], rcond=None)[0]
            guess = design @ coef
        predicted.append((point @ coef)[1] + 1)
    # Exclude fitted image peaks so a reused source cannot count twice.
    available = np.delete(xy, np.unique(idx[mask]), axis=0)
    held = cKDTree(available)
    projection = test_design @ coef
    projection = projection[np.all((projection >= 15) & (projection < np.array(data.shape[::-1])-15), axis=1)]
    counts = []
    for delta in [0, -30, 30]:
        dist, index = held.query(projection + [delta, 0])
        counts.append(len(np.unique(index[dist < 1.5])))
    return [row["image"], *[f"{a:.1f}" for a in predicted], len(projection), *counts]


if __name__ == "__main__":
    with (HERE / "predictions.csv").open() as stream:
        images = [r for r in csv.DictReader(stream) if r["image"].startswith("J04")]
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow("image affine_y quadratic_y test_stars matches minus30px plus30px".split())
    table.writerows(check(row) for row in images)
    if "--check" in sys.argv and out.getvalue() != (HERE / "plate.csv").read_text():
        raise SystemExit("Plate validation changed")
    print(out.getvalue(), end="")
