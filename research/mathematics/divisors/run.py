"""Check the divisor test against all positive factorizations of (m + 1)/4."""

import argparse
import csv
import io
from functools import cache
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = 256
LIMIT = 65535


def witnesses(h):
    if h < 1:
        raise ValueError("h must be positive")
    c = max((i for i in range(1, isqrt(h // 4) + 1) if h % (4*i*i) == 0), default=0)
    step = h // c if c else 4*h
    exceptional = {}
    bound = (h - 1) // 3
    for w in range(1, bound + 1):
        for c in range(1, bound // w + 1):
            if w == c:
                continue
            for d in range(1, bound // (w*c) + 1):
                delta = h - 4*w*c*d
                if delta == 0 or (c - w) % delta:
                    continue
                b = (c - w) // delta
                if b <= 0:
                    continue
                m = 4*b*c*d - 1
                if (m + 1) % step:
                    exceptional[m] = b, c, d
    return step, exceptional


@cache
def factors(n):
    small = [i for i in range(1, isqrt(n) + 1) if n % i == 0]
    return small + [n // i for i in reversed(small) if i*i != n]


def direct():
    by_h = [set() for _ in range(H + 1)]
    for k in range(1, (LIMIT + 1) // 4 + 1):
        m = 4*k - 1
        for b in factors(k):
            inv = pow(b, -1, m)
            for c in factors(k // b):
                for h in range(c * inv % m, H + 1, m):
                    by_h[h].add(m)
    return by_h


def verify_identity(h, m, b, c, d):
    # The cleared identity has degree one, so two evaluations suffice.
    r = -pow(h, -1, m) % m
    for n in (r, r + m):
        a, rem = divmod(b + n*c, m)
        if rem or min(a, b, c, d) <= 0 or 4*a*b*c*d != a + b + n*c:
            raise ValueError(f"Bad certificate for h={h}, m={m}")


def results():
    reference = direct()
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(["h", "step", "extra_moduli", "minimal_extra_divisors", "checked_moduli"])
    for h in range(1, H + 1):
        step, extra = witnesses(h)
        expected = set(range(step - 1, LIMIT + 1, step)) | set(extra)
        if expected != reference[h]:
            raise ValueError(f"Mismatch for h={h}: {sorted(expected ^ reference[h])[:8]}")
        for m in expected:
            if gcd(h, m) != 1:
                raise ValueError(f"Nonunit h={h}, m={m}")
            if m in extra:
                if m > max(h - 4, (h - 1)**2 // 4 - h):
                    raise ValueError(f"Exceeded the bound at h={h}, m={m}")
                verify_identity(h, m, *extra[m])
            elif h % 4:
                verify_identity(h, m, 1, h, (m + 1) // step)
            else:
                c = h // step
                verify_identity(h, m, (m + 1) // step, c, h // (4*c*c))
        minimal = [m for m in sorted(extra) if not any(d in expected for d in factors(m) if d < m)]
        table.writerow([h, step, len(extra), " ".join(map(str, minimal)), len(expected)])
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE / "divisors.csv"
    data = results()
    if args.check:
        if path.read_text() != data:
            raise SystemExit("Divisor table changed")
        print(f"Verified h from 1 to {H} for all direct moduli through {LIMIT}")
    else:
        path.write_text(data)
