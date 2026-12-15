"""Reproduce the paired job-shop pilot with Python 3.12 and no network access."""

import argparse
import csv
import hashlib
import io
from fractions import Fraction
from pathlib import Path

OUTPUT = Path(__file__).with_name("trials.csv")
HORIZON = 1440
MODULUS = 2147483647
RULES = ("edd", "cr", "llf")
SEEDS = (
    (840612802, 398197754),
    (1314640371, 386720536),
    (1227221349, 316176388),
    (342269428, 1806358582),
    (1603221416, 1501949241),
    (1357584978, 1734077082),
    (44531661, 1374316395),
    (302545136, 2092186050),
    (1153780144, 1393392374),
    (73896786, 1544979948),
)


def draws(seed):
    while True:
        seed = 16807 * seed % MODULUS
        yield seed


def shop(time_seed, route_seed, size=15):
    times, routes = draws(time_seed), draws(route_seed)
    jobs = []
    for _ in range(size):
        machines = list(range(size))
        for i in range(size):
            j = i + next(routes) * (size - i) // MODULUS
            machines[i], machines[j] = machines[j], machines[i]
        jobs.append([(m, 1 + next(times) * 99 // MODULUS) for m in machines])
    return jobs


def simulate(jobs, deadlines, rule, horizon):
    ready = [0] * len(jobs)
    free = [0] * len(jobs[0])
    step = [0] * len(jobs)
    remaining = [sum(t for _, t in job) for job in jobs]
    overtime = 0

    def dispatch(j):
        machine, _ = jobs[j][step[j]]
        start = max(ready[j], free[machine])
        until_due = deadlines[j] - start
        if rule == "edd":
            priority = deadlines[j]
        elif rule == "cr":
            priority = Fraction(until_due, remaining[j])
        elif rule == "llf":
            priority = until_due - remaining[j]
        else:
            raise ValueError(rule)
        # Each order can request just one machine, so simultaneous starts commute.
        return start, priority, j

    for _ in range(sum(map(len, jobs))):
        start, _, j = min(dispatch(j) for j, left in enumerate(remaining) if left)
        machine, duration = jobs[j][step[j]]
        finish = start + duration
        ready[j] = free[machine] = finish
        remaining[j] -= duration
        step[j] += 1
        overtime += max(0, finish - max(horizon, start))

    late = sum(t > due for t, due in zip(ready, deadlines, strict=True))
    return late, overtime


def verify():
    # Digest of the one-based 4×4 verification example from OR-Library jobshop2.
    jobs = shop(1166510396, 164000672, size=4)
    data = bytes(n for job in jobs for m, t in job for n in (m + 1, t))
    reference = "44a19a2540e1e980bfe9c38e6e7336e5f3c8448e3f244f06ba15656f47a3d566"
    if hashlib.sha256(data).hexdigest() != reference:
        raise ValueError("Benchmark generator disagrees with the reference example")
    # Both jobs start together, then exchange machines at t=3 and finish exactly on time.
    parallel = [[(0, 3), (1, 2)], [(1, 2), (0, 1)]]
    queued = [[(0, 2), (1, 3)], [(0, 1), (1, 7)]]
    for rule in RULES:
        if simulate(parallel, [5, 4], rule, 2) != (0, 4):
            raise ValueError(f"Incorrect concurrent dispatch or overtime for {rule}")
        overtime = 4 if rule == "edd" else 3
        if simulate(queued, [6, 8], rule, 8) != (1, overtime):
            raise ValueError(f"Incorrect priority under contention for {rule}")


def run():
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    fields = [f"{rule}_{metric}" for rule in RULES for metric in ("late", "overtime")]
    writer.writerow(["shop", "due_factor", *fields])
    for factor in (Fraction(3, 2), Fraction(2), Fraction(5, 2)):
        rows = []
        for i, seeds in enumerate(SEEDS, 1):
            jobs = shop(*seeds)
            due = [factor * sum(t for _, t in job) for job in jobs]
            scores = [simulate(jobs, due, rule, HORIZON) for rule in RULES]
            row = [value for score in scores for value in score]
            writer.writerow([f"ta{i:02}", float(factor), *row])
            rows.append(row)
        totals = dict(zip(fields, map(sum, zip(*rows)), strict=True))
        print(f"Deadline factor {float(factor)}", totals)
    return output.getvalue().encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare against trials.csv without writing")
    args = parser.parse_args()
    verify()
    data = run()
    if args.check:
        if data != OUTPUT.read_bytes():
            raise SystemExit("The paired schedules differ from trials.csv")
    else:
        OUTPUT.write_bytes(data)
