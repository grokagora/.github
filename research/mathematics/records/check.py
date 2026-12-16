"""Verify the balanced tilings and exclude smaller rectangles by counting rows."""
import csv
from collections import Counter
from itertools import product
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def grid(x, y, side, across, down):
    for j in range(down):
        for i in range(across):
            yield x + i*side, y + j*side, side


def panel(x, y):
    yield from grid(x, y, 7, 4, 2)
    yield from grid(x+28, y, 6, 6, 1)
    yield x+28, y+6, 8
    yield from grid(x+36, y+6, 7, 4, 2)
    yield from grid(x, y+14, 6, 6, 1)


def construction():
    yield from grid(0, 0, 7, 3, 8)
    yield from panel(21, 0)
    yield from panel(21, 20)
    yield from grid(21, 40, 8, 8, 2)
    yield from grid(85, 0, 6, 4, 8)
    yield from grid(85, 48, 8, 3, 1)
    yield from grid(109, 0, 8, 5, 7)


def load(name):
    with (HERE / name).open(newline="") as source:
        reader = csv.reader(source)
        if next(reader) != ["x", "y", "side"]:
            raise ValueError("Unexpected coordinate format")
        return [tuple(map(int, row)) for row in reader]


def verify(tiles, width, height, sizes, count):
    if Counter(s for x, y, s in tiles) != dict.fromkeys(sizes, count):
        raise ValueError("Wrong number of squares")
    used = set()
    for x, y, s in tiles:
        if not (0 <= x <= width-s and 0 <= y <= height-s):
            raise ValueError(f"Outside the rectangle at {(x, y)}")
        for i in range(x, x+s):
            for j in range(y, y+s):
                if (i, j) in used:
                    raise ValueError(f"Overlap at {(i, j)}")
                used.add((i, j))
    if len(used) != width*height:
        raise ValueError("Uncovered unit cells")
    return len(used)


def reject(w, h, k):
    for width, height in ((w, h), (h, w)):
        if height % 2 and width % 7:
            return "seven colors"
        if not ((width+7)//8 * height <= 21*k <= width//6 * height):
            return "slice count"
        reachable = {0}
        for length in range(1, width+1):
            if any(length-s in reachable for s in (6, 7, 8)):
                reachable.add(length)
        if any(width-s not in reachable for s in (6, 7, 8)):
            return "missing size"
    raise ValueError(f"Unresolved dimensions at {k=}, {w=}, {h=}")


def audit():
    reasons = Counter()
    for k in range(1, 56):
        area = 149*k
        for w in range(1, isqrt(area)+1):
            if area % w == 0:
                reasons[reject(w, area//w, k)] += 1
    return reasons


def rows(width):
    if width == 0:
        yield ()
    for side in range(9, min(width, 14)+1):
        for suffix in rows(width-side):
            yield (side,) + suffix


def reject_width(width):
    choices = list(rows(width))
    if not choices or any(all(side not in r for r in choices) for side in range(9, 15)):
        return "missing size"
    counts = {len(r) for r in choices}
    if not min(counts)*811 <= 69*width <= max(counts)*811:
        return "row count"
    if counts != {3, 4}:
        raise ValueError(f"Unexpected row counts at {width=}")
    fours = 69*width - 3*811
    threes = 811 - fours
    if all((r[:2] == (9, 9)) == (len(r) == 4) for r in choices) and fours % 9:
        return "nine-row divisibility"
    # A row weight is the sum of its tiles’ weights. Every side s occurs s*width times.
    for weights in product(range(3), repeat=6):
        budget = sum(s*width*weights[s-9] for s in range(9, 15))
        costs = [(len(r), sum(weights[s-9] for s in r)) for r in choices]
        least = {n: min(c for length, c in costs if length == n) for n in counts}
        if threes*least[3] + fours*least[4] > budget:
            return "weighted rows"
    raise ValueError(f"Unresolved candidate at {width=}")


if __name__ == "__main__":
    tiles = load("tiles.csv")
    if sorted(tiles) != sorted(construction()):
        raise ValueError("Coordinate file differs from the construction")
    cells = verify(tiles, 149, 56, range(6, 9), 56)
    print(f"{len(tiles)} squares cover {cells} cells exactly once")
    reasons = audit()
    print(f"{sum(reasons.values())} smaller dimension pairs excluded", dict(reasons))

    tiles = load("tiles-9-14.csv")
    cells = verify(tiles, 48, 811, range(9, 15), 48)
    print(f"{len(tiles)} squares cover {cells} cells exactly once")
    if any(811 % d == 0 for d in range(2, isqrt(811)+1)):
        raise ValueError("Area per set must be prime")
    reasons = Counter(reject_width(w) for w in range(1, 48))
    print(f"{sum(reasons.values())} smaller widths excluded", dict(reasons))
