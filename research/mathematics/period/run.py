"""Find the successive mean-gap records up to the ninth-prime period."""

import argparse
import csv
import hashlib
import io
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from math import isqrt, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "results.csv"
G = 25878772920
LIMIT = 31 * G
DIGEST = "56cca86963c4c53c990be21c6af6f61cabc3cd2d82c79678b4fb7fb983d1c348"
# Feasible lower bounds for pruning. Every count is checked again.
BOUNDS = {
    1: 2101514, 2: 4141115, 3: 6144560, 6: 12195744,
    12: 24264881, 18: 36375508, 24: 48451180, 31: 31620848,
}


def incumbent(period):
    return max(Fraction(k * G, n) for k, n in BOUNDS.items() if k * G <= period)


def squares(ps):
    return prod((p - 1) // 2 for p in ps)


def supports(base, length, multiplier):
    smallest = (5, 7, 11, 13, 17, 19, 23, 29)
    bound = LIMIT // (base * multiplier * prod(smallest[:length - 1]))
    pool = [p for p in range(5, bound + 1, 2) if all(p % d for d in range(3, isqrt(p) + 1, 2))]

    def visit(prefix, start):
        remaining = length - len(prefix)
        if not remaining:
            yield prefix
            return
        for i in range(start, len(pool) - remaining + 1):
            # The smallest possible completion has the strongest square bound.
            trial = prefix + tuple(pool[i:i + remaining])
            period = base * multiplier * prod(trial)
            if period > LIMIT or Fraction(base * prod(trial), squares(trial)) < incumbent(period):
                break
            yield from visit(prefix + (pool[i],), i + 1)

    yield from visit((), 0)


def candidates():
    groups = {}
    for k in range(1, 31):
        for ps in supports(24, 8, k):
            rest = k
            for p in (2, 3, *ps):
                while rest % p == 0:
                    rest //= p
            if rest == 1:
                groups.setdefault((24, ps), []).append(k)
    for base in (12, 24):
        for ps in supports(base, 9, 1):
            groups[base, ps] = [1]
    return groups


def replay(groups, jobs):
    scratch = HERE / ".scratch"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as tmp:
        binary = Path(tmp) / "count"
        subprocess.run(["c++", "-std=c++17", "-O3", str(HERE / "count.cpp"), "-o", str(binary)], check=True)

        def evaluate(item):
            (base, ps), ks = item
            line = " ".join(map(str, (base, len(ps), len(ks), *ps, *ks))) + "\n"
            if base * prod(ps) == LIMIT:
                digest = hashlib.sha256()
                size = 0
                with subprocess.Popen([binary, "--sorted"], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
                    proc.stdin.write(line.encode())
                    proc.stdin.close()
                    while block := proc.stdout.read(1 << 20):
                        size += len(block)
                        digest.update(block)
                    if proc.wait() or digest.hexdigest() != DIGEST or size % 8:
                        raise ValueError("Final survivor digest mismatch")
                return [(LIMIT, size // 8)]
            output = subprocess.run([binary], input=line, text=True, stdout=subprocess.PIPE, check=True)
            return [tuple(map(int, row.split())) for row in output.stdout.splitlines()]

        with ThreadPoolExecutor(max_workers=jobs) as pool:
            return dict(row for group in pool.map(evaluate, groups.items()) for row in group)


def write_table(groups, counts):
    bounds = {}
    for (base, ps), ks in groups.items():
        if ks != list(range(1, max(ks) + 1)) or max(ps) > 109:
            raise ValueError(f"Unexpected prime or multiplier range for {ps}")
        for k in ks:
            bounds[base * prod(ps) * k] = squares(ps) * k
    if counts.keys() != bounds.keys():
        raise ValueError("Comparison list changed")
    for k, n in BOUNDS.items():
        if counts[k * G] != n:
            raise ValueError(f"Pruning threshold failed at multiplier {k}")

    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(("period", "unit_squares", "survivors", "record"))
    best = Fraction(0)
    for m in sorted(counts):
        n = counts[m]
        if n < bounds[m]:
            raise ValueError(f"Lost a unit square at period {m}")
        gap = Fraction(m, n)
        record = gap > best
        if gap == best:
            raise ValueError(f"Record tie at period {m}")
        best = max(best, gap)
        table.writerow((m, bounds[m], n, int(record)))
        if record:
            print(f"{m:>13}  {n:>10}  {float(gap):.6f}")
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without rewriting")
    parser.add_argument("--bounds-only", action="store_true", help="check the period list and recorded rankings")
    parser.add_argument("--jobs", type=int, default=2, help="concurrent computations")
    args = parser.parse_args()
    groups = candidates()
    if args.bounds_only:
        with TABLE.open(encoding="utf-8") as file:
            counts = {int(r["period"]): int(r["survivors"]) for r in csv.DictReader(file)}
    else:
        counts = replay(groups, args.jobs)
    text = write_table(groups, counts)
    if args.check or args.bounds_only:
        if TABLE.read_text(encoding="utf-8") != text:
            raise SystemExit("Results differ from the recorded comparison")
    else:
        TABLE.write_text(text, encoding="utf-8")
    print(f"Checked {len(counts)} candidate periods." + (" Finite counts reused." if args.bounds_only else ""))


if __name__ == "__main__":
    main()
