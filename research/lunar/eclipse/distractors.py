"""Add separate 12-hour clips to the two collections and repeat the date-free search."""

import argparse
import csv
import gzip
import io
import time
from datetime import timedelta

import numpy as np
from obspy import UTCDateTime, read

from learn import extract, grid_path
from prepare import aligned
from transit import HERE, START, geometry, load, save
from transit_input import summarize
from untimed import METHODS, SITES, evaluate, pack, prepare, sweep
from wide_fetch import begin, moons, path

READERS = (*METHODS, "compact_energy")
CLOCK = time.perf_counter_ns
ARCHIVE = HERE / "extra-clips.csv.gz"


def sources():
    for part in ("train", "test"):
        for t, _ in moons(part):
            day = t.date().isoformat()
            if day < START["16"]:
                continue
            for site in SITES:
                yield day, site, np.load(grid_path(t, site))
            if part != "test":
                continue
            start = begin(t)
            stream = read(str(path(t)), format="MSEED")
            for h in range(-48, 49, 12):
                if not h:
                    continue
                left = t + timedelta(hours=h - 6)
                if not start <= left <= start + timedelta(hours=60):
                    continue
                epoch = UTCDateTime(left)
                section = stream.slice(epoch - 120, epoch + 43320)
                for site in SITES:
                    blocks = aligned(section, site, epoch)
                    if blocks is None:
                        blocks = np.full((4320, 530), np.nan, dtype="f")
                    yield f"{day}{h:+d}h", site, blocks


def build(data, check, timing):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        ["clip", "site", "method", "blocks", *(f"x{i}" for i in range(144))]
    )
    times = []
    stamp = CLOCK()
    for i, (name, site, blocks) in enumerate(sources()):
        count = int(np.isfinite(blocks[1080:3240, 0]).sum())
        costs = {"shared": CLOCK() - stamp}
        for method in ("band", "energy") if (i // 2 + i) % 2 else ("energy", "band"):
            before = CLOCK()
            values = summarize(extract(blocks, method))
            costs[method] = CLOCK() - before
            if len(name) == 10:
                n, ref = data[name][site, method]
                if count != n or not np.array_equal(
                    values, np.array(ref, dtype=float), equal_nan=True
                ):
                    raise ValueError(f"{name} S{site} differs from transit inputs")
            else:
                writer.writerow(
                    [
                        name,
                        site,
                        method,
                        count,
                        *(repr(float(x)) if np.isfinite(x) else "" for x in values),
                    ]
                )
        times.append([name, site, costs["shared"], costs["band"], costs["energy"]])
        stamp = CLOCK()
    payload = out.getvalue().encode()
    if check:
        if gzip.decompress(ARCHIVE.read_bytes()) != payload:
            raise ValueError("Check extra clips")
    else:
        ARCHIVE.write_bytes(gzip.compress(payload, mtime=0))
    if timing:
        save(
            "extraction-times.csv",
            ["clip", "site", "shared", "band", "energy"],
            times,
            False,
        )


def add(data, archive=ARCHIVE):
    with gzip.open(archive, "rt") as fp:
        rows = csv.reader(fp)
        next(rows)
        for day, site, method, n, *fields in rows:
            data.setdefault(day, {})[site, method] = (
                int(n),
                [float(x) if x else None for x in fields],
            )


def search(data, check, timing):
    targets = {d for d, s in geometry() if s == "16"}
    rows = []
    times = []
    for group in ("original", "extended"):
        if group == "extended":
            add(data)
        for i in range(8 if timing else 1):
            order = READERS[i % 4 :] + READERS[: i % 4]
            for method in order:
                before = CLOCK()
                clips = [prepare(data, site, method) for site in SITES]
                packed = pack(clips, method.startswith("compact"))
                start = CLOCK()
                results = list(sweep(clips))
                end = CLOCK()
                times.append(
                    [group, i, method, len(packed), start - before, end - start]
                )
                if i:
                    continue
                candidates = list(evaluate(clips, results, targets))
                choice = max(range(len(results)), key=lambda j: results[j][1])
                print(
                    group,
                    method,
                    len(clips[0][0]),
                    len(packed),
                    *candidates[choice],
                    flush=True,
                )
                rows.extend([[group, method, *row] for row in candidates])
    save(
        "distractors.csv",
        ["group", "method", "lag", "mean", "eligible", "hits", "pairs"],
        rows,
        check,
    )
    if timing:
        save(
            "pair-times.csv",
            ["group", "trial", "method", "bytes", "encode", "match"],
            times,
            False,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--time", action="store_true")
    args = parser.parse_args()
    data = load()
    if args.build:
        build(data, args.check, args.time)
    search(data, args.check, args.time)
