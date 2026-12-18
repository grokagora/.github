"""Explore direction of the antenna's cast shadow in two overlapping frames."""

from itertools import product
from math import atan2, cos, degrees, radians, sin, tan

FRAMES = {
    "AS15-87-11843": [(1637, 1463), (1926, 1663), (1130, 1968)],
    "AS15-87-11844": [(978, 1438), (1248, 1614), (513, 1988)],
}


def turn(points, horizon, focal, roll):
    r = radians(roll)
    p = atan2(1190 - horizon, focal)

    def ground(x, y):
        x -= 1130
        y -= 1190
        u = cos(r) * x + sin(r) * y
        d = -sin(r) * x + cos(r) * y
        down = d * cos(p) + focal * sin(p)
        return u / down, (focal * cos(p) - d * sin(p)) / down

    (x, y), (a, b), (i, j) = [ground(*pt) for pt in points]
    return degrees(atan2(i, j) - atan2(x - a, y - b))


def shift(point, size):
    return [(point[0] + x, point[1] + y) for x, y in product([-size, 0, size], repeat=2)]


def expected():
    phi, lam, az, el = map(radians, [26.13407, 3.62981, 107, 31.2])
    e, n, z = -sin(lam), -sin(phi) * cos(lam), cos(phi) * cos(lam)
    return degrees(atan2(e * cos(az) - n * sin(az), z / tan(el) - e * sin(az) - n * cos(az)))


if __name__ == "__main__":
    print(f"Mean Earth pointing, horizontal terrain {expected():.1f}°")
    for frame, points in FRAMES.items():
        tip, base, helmet = points
        print(frame, f"nominal {turn(points, 600, 2730, 0):.1f}°")
        picks = list(product(shift(tip, 5), shift(base, 10), shift(helmet, 25)))
        for h in [500, 600, 700, 780, 850, 960]:
            angles = [turn(pts, h, f, r) for pts, f, r in product(picks, [2500, 2730, 3000], [-2, 0, 2])]
            print(h, f"{min(angles):.1f}° to {max(angles):.1f}°")
