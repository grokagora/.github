"""Enumerate the integer points on a plane cut by linear inequalities."""
from itertools import combinations
from math import gcd


def floor_sum(n, a, b, m):
    """Sum floor((a*t+b)/m) for 0 <= t < n, with m positive."""
    total = 0
    while n:
        q, a = divmod(a, m)
        r, b = divmod(b, m)
        total += q*n*(n-1)//2 + r*n
        n, b = divmod(a*n + b, m)
        a, m = m, a
    return total


def columns(lo, hi, lower, upper):
    a, b, m = lower
    c, d, n = upper
    if lo == hi:
        for s in range(-((-a*lo-b)//m), (c*lo+d)//n + 1):
            yield lo, s
        return
    size = hi - lo + 1
    count = size + floor_sum(size, -a, -a*lo-b, m) + floor_sum(size, c, c*lo+d, n)
    if count:
        mid = (lo + hi) // 2
        yield from columns(lo, mid, lower, upper)
        yield from columns(mid + 1, hi, lower, upper)


def sections(lo, hi, lower, upper):
    # Isolate integer crossings so a singleton feasible slice cannot disappear.
    cuts = {lo, hi + 1}
    for (a, b, m), (c, d, n) in combinations(lower + upper, 2):
        slope = a*n - c*m
        if slope == 0:
            continue
        t = (d*m - b*n) // slope
        if lo <= t <= hi:
            cuts.update((t, t + 1))
    edges = sorted(cuts)
    for left, end in zip(edges, edges[1:]):
        a, b, m = lower[0]
        for x, y, z in lower[1:]:
            if (x*left+y)*m > (a*left+b)*z:
                a, b, m = x, y, z
        c, d, n = upper[0]
        for x, y, z in upper[1:]:
            if (x*left+y)*n < (c*left+d)*z:
                c, d, n = x, y, z
        if (a*left+b)*n <= (c*left+d)*m:
            yield from columns(left, end - 1, (a, b, m), (c, d, n))


def plane(p, q, r, first, last, constraints):
    """Return p*A + q*B + r*C = 1 with first <= C <= last and linear upper bounds."""
    g = gcd(p, q)
    if gcd(g, r) != 1:
        return
    z = pow(r, -1, g)
    lo, hi = -((z-first)//g), (last-z)//g
    if lo > hi:
        return
    p, q = p // g, q // g
    u = pow(p, -1, abs(q)) if q else p
    v = (1-p*u)//q if q else 0
    h = (1-r*z)//g
    lower, upper = [], []
    for a, b, c, limit in constraints:
        scale = a*u + b*v
        slope = scale*r - c*g
        offset = limit - scale*h - c*z
        step = a*q - b*p
        if step > 0:
            upper.append((slope, offset, step))
        elif step < 0:
            lower.append((-slope, -offset, -step))
        elif slope > 0:
            lo = max(lo, -(offset//slope))
        elif slope < 0:
            hi = min(hi, offset//(-slope))
        elif offset < 0:
            return
        if lo > hi:
            return
    for t, s in sections(lo, hi, lower, upper):
        yield (h-r*t)*u + q*s, (h-r*t)*v - p*s, z + g*t
