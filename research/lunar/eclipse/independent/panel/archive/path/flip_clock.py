"""Compare the Apollo 15 station timer and command receipts to magnetic gaps."""

import csv
from datetime import datetime
from itertools import pairwise

from field import HERE
from month import station_frames


def inspect():
    commands = set()
    samples = set()
    for t, code, slot, value, _ in station_frames():
        if code in (0o127, 0o131, 0o032, 0o033):
            commands.add((t, code))
        if slot == 10 and (value < 32 or value > 128):
            samples.add((t, int(value > 128)))
    return sorted(commands), sorted(samples)


def match(pulses):
    with (HERE / "month.csv").open() as fp:
        for row in csv.DictReader(fp):
            if row["preserved"] != "1" or float(row["separation_s"]) < 300:
                continue
            t = datetime.fromisoformat(row["last_valid"])
            a, b = min(pulses, key=lambda pair: abs(t - pair[1]))
            yield (
                t,
                round((t - b).total_seconds(), 3),
                round((t - a).total_seconds(), 3),
                row["commands"],
            )


def main():
    commands, samples = inspect()
    print("commands")
    for t, c in commands:
        print(t, f"{c:03o}")
    print("timer transitions")
    pulses = []
    for (a, u), (b, v) in pairwise(samples):
        if u != v:
            pulses.append((a, b))
            print(a, b, u, v)
    print("gap start, minimum and maximum seconds after nearest transition, commands")
    for row in match(pulses):
        print(*row)


if __name__ == "__main__":
    main()
