"""Generate signed, normalized station templates from the locked alignments."""

from collections import defaultdict

from train import HERE, RATE, normalized, np, records, rows, signal_a7, trace, window

FAMILIES = ("A6", "A7", "A74", "A22")
HORIZONTAL = ("mh1", "mh2")
VERTICAL = ("mhz",)


def configure(stations, channels):
    signal_a7.trace = trace
    signal_a7.CHANNELS = dict.fromkeys(stations, channels)


def stacks(stations, channels, intervals):
    configure(stations, channels)
    groups = defaultdict(list)
    for row in rows(HERE / "offsets.csv"):
        key, family = row["event"], row["family"]
        t = round(float(row["aligned_s"])*RATE)
        for station, record in zip(stations, records(key[:8], stations), strict=True):
            for start in intervals:
                x = window([record], t, start)
                if x is not None:
                    groups[family, station, start].append(int(row["sign"])*normalized(x))
    output, counts = {}, []
    for family in FAMILIES:
        for station in stations:
            for start in intervals:
                key = family, station, start
                count = len(groups[key])
                if count < 2:
                    raise ValueError(f"Only {count} examples for {key}")
                output[key] = normalized(np.sum(groups[key], axis=0))
                counts.append((*key, count))
    return output, counts
