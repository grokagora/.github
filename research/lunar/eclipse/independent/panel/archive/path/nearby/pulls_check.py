# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Compare radio counts during core extraction with Apollo 15 seismic and solar data."""

import argparse
import csv
import hashlib
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

import numpy as np
from motion import HERE, LP_WORDS, TAPE_WORDS, stamp, table
from pause import SP_WORDS, scan

BEGIN = 9 * 3600 + 38 * 60
A = 9 * 3600 + 43 * 60 + 36
B = 9 * 3600 + 51 * 60 + 57
END = 9 * 3600 + 59 * 60
LATER = 10 * 3600 + 5 * 60 + 27
JOURNAL = "https://apollojournals.org/alsj/a15/a15.coreextract.html"
SHA = "4355ea5d96870eb6453c7278a43f0d0ba3a49e951badcfbe79233544e208cc6f"


def calls(cache):
    cache.mkdir(parents=True, exist_ok=True)
    file = cache / "core.html"
    if not file.exists():
        subprocess.run(["curl", "-fsSL", "--retry", "3", JOURNAL, "-o", file], check=True)
    data = file.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Check extraction transcript for changes")
    text = re.sub("<[^>]+>", "", data.decode("latin-1"))
    # Both crew members speak on successive lines just before the count.
    crew = set(re.findall(r"^\s*164:13:4[13] (\w+):", text, re.MULTILINE))
    if len(crew) != 2:
        raise ValueError("Check speaker tags")
    seen = {}
    for m in re.finditer(
        r"^\s*164:(\d\d):(\d\d) (\w+):(.+?)(?=\n\s*164:|\n\s*\n)",
        text,
        re.MULTILINE | re.DOTALL,
    ):
        minute, second, who, phrase = m.groups()
        if who not in crew:
            continue
        t = 9 * 3600 + 34 * 60 + int(minute) * 60 + int(second)
        if A <= t < B:
            seen[t] = seen.get(t, False) or bool(re.search(r"1,\s*2", phrase))
    return np.array(sorted(seen)), np.array([seen[i] for i in sorted(seen)])


def series(source, stop=LATER + 20):
    from commands import pse

    records = np.fromfile(pse.fetch(source), ">u4").reshape(-1, 4864)
    head = records[:, :4].view(">u2")
    if not np.all(head[:, [0, 1, 4, 5]] == [1, 15, 1971, 0]):
        raise ValueError("Unexpected core tape format")
    raw = records[:, 4:].reshape(-1, 18)
    hi, lo, sync = raw[:, :3].T
    t = ((hi.astype(np.int64) << 4) + (lo >> 28) - 214 * 86400000) / 1000
    use = (t >= BEGIN) & (t < stop)
    errors = ((head[:, 7, None] >> np.arange(3)) & 1).reshape(-1).repeat(90)
    t = t[use]
    if np.any(np.diff(t) <= 0):
        raise ValueError("Nonmonotone clock")
    ok = np.array(
        [
            pse.invalid(int(f), 0, int(h), int(l), int(s), int(w)) is None
            for f, h, l, s, w in zip(errors[use], hi[use], lo[use], sync[use], raw[use, 10])
        ]
    )
    fields = ((raw[use, 2:, None] >> [22, 11, 0]) & 1023).reshape(len(t), 48)
    ok &= (((sync[use] >> 1) & 127) < 90) & (fields[:, TAPE_WORDS.index(46)] <= 255)
    lp = fields[:, [TAPE_WORDS.index(i) for i in LP_WORDS]].reshape(-1, 4, 3)
    sp = fields[:, [TAPE_WORDS.index(i) for i in SP_WORDS]]
    return t[ok], sp[ok], lp[ok]


def seismic(source, stop=LATER + 20):
    t, sp, lp = series(source, stop)
    ds = np.diff(sp, axis=1)[:, np.diff(SP_WORDS) == 2]
    dl = np.diff(lp, axis=1)
    return t, {
        "SP": np.sqrt(np.mean(ds**2, axis=1)),
        "LP": np.sqrt(np.mean(dl**2, axis=(1, 2))),
    }


def compare(times, labels, values, lo, hi):
    select = (times >= lo) & (times < hi)
    idx = times[select]
    positive = labels[select]
    where = lo - BEGIN + (idx[None, :] - lo + np.arange(hi - lo)[:, None]) % (hi - lo)
    x, y = values[where][:, positive], values[where][:, ~positive]
    diff = x[:, :, None] - y[:, None, :]
    wins = ((diff > 0) + 0.5 * (diff == 0)).sum((1, 2))
    return [
        x.shape[1],
        y.shape[1],
        round(np.median(x[0]), 3),
        round(np.median(y[0]), 3),
        round(wins[0] / diff[0].size, 4),
        int(sum(wins >= wins[0])),
        len(wins),
        np.argmax(wins),
    ]


def motion(cache, source, check):
    times, labels = calls(cache)
    t, metrics = seismic(source)
    grid = np.arange(BEGIN, LATER + 1)
    detail = [[stamp(i), int(v)] for i, v in zip(times, labels)] + [[stamp(LATER), 0]]
    summary = []
    mid = (A + B) // 2
    for name, y in metrics.items():
        for width in [10, 5, 15]:
            score, n = scan(t, y, grid, width, 0.8)
            if not np.all(np.isfinite(score)):
                raise ValueError("Insufficient coverage")
            for part, lo, hi in [("all", A, B), ("first", A, mid), ("last", mid, B)]:
                summary.append([name, width, part, *compare(times, labels, score, lo, hi)])
            retained = []
            for i, t0 in enumerate(times):
                if not retained or t0 - times[retained[-1]] >= width:
                    retained.append(i)
            summary.append(
                [name, width, "spaced", *compare(times[retained], labels[retained], score, A, B)]
            )
            outside = (times != 9 * 3600 + 47 * 60 + 44) & (times != 9 * 3600 + 49 * 60 + 49)
            summary.append(
                [name, width, "omit_two", *compare(times[outside], labels[outside], score, A, B)]
            )
            if width == 10:
                pool = score[: END - BEGIN - width + 1]
                for row, s in zip(detail, [*times, LATER]):
                    value = score[s - BEGIN]
                    row.extend(
                        [round(value, 3), 1 + sum(pool > value) if s != LATER else "", n[s - BEGIN]]
                    )
    table(
        summary,
        "pulls_ranks.csv",
        "metric seconds part counts others median_count median_other fraction equal_or_better shifts best_shift",
        check,
    )
    table(detail, "pulls.csv", "start_utc pulling sp sp_rank sp_n lp lp_rank lp_n", check)


def solar(source, cache, check):
    import field
    from commands import HADLEY, frames, pse

    rows = []
    for src, center in [
        (HADLEY, datetime(1971, 7, 31, 19, 9, 38)),
        (source, datetime(1971, 8, 2, 9, 51, 55)),
    ]:
        first = center - timedelta(seconds=378 if src == HADLEY else 499)
        end = center + timedelta(seconds=378)
        data = list(frames(src, first, end))
        for t, r, cmd, slot, v, _ in data:
            if cmd or r or v > 255 or slot >= 90:
                raise ValueError(f"Check frame {t}")
            if slot in pse.SOLAR or slot in [27, 30, 42, 23, 38, 68]:
                offset = (t - center).total_seconds()
                zone = "before" if offset < -78 else "after" if offset >= 78 else "inside"
                rows.append(
                    [
                        t.isoformat(timespec="milliseconds"),
                        slot,
                        v,
                        zone if offset >= -378 else "early",
                    ]
                )
        for slot in pse.SOLAR:
            a, b, c = [
                [
                    v
                    for t, r, cmd, k, v, _ in data
                    if k == slot and lo <= (t - center).total_seconds() < hi
                ]
                for lo, hi in [(-378, -78), (-78, 78), (78, 378)]
            ]
            if min(len(a), len(c)) < 3 or len(b) < 2:
                raise ValueError("Solar coverage")
            ref = min(median(a), median(c))
            print(
                center.date(),
                slot,
                median(a),
                b,
                median(c),
                min(b) <= 0.8 * ref if ref > 0 else "no baseline",
            )
    table(rows, "pulls_solar.csv", "utc slot count zone", check)
    observed = set()
    starts = []
    for t, r, cmd, k, v, _ in frames(
        HADLEY, datetime(1971, 7, 31, 18, 50), datetime(1971, 7, 31, 19, 34)
    ):
        if r or v > 255:
            continue
        if cmd == 0o27 or (k in pse.SOLAR and k not in observed and v > 0):
            starts.append(
                [
                    t.isoformat(timespec="milliseconds"),
                    "command_027" if cmd == 0o27 else pse.SOLAR[k],
                    v if cmd != 0o27 else "",
                ]
            )
            if k in pse.SOLAR:
                observed.add(k)
    block = next(field.blocks(cache, field.VECTORS))
    ms = field.six(block[12 + 1842 : 12 + 1848])
    starts.append(
        [
            (datetime(1970, 12, 31) + timedelta(milliseconds=ms)).isoformat(timespec="milliseconds"),
            "first_full_magnetic_record",
            "",
        ]
    )
    table(sorted(starts), "pulls_startup.csv", "utc event count", check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--cache", type=Path, default=HERE.parent / ".raw")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    archive = args.archive.resolve()
    sys.path[:0] = [str(archive), str(archive / "path")]
    with (archive / "path" / "ignitions.csv").open() as fp:
        second = next(r for r in csv.DictReader(fp) if r["site"] == "15")
    motion(args.cache, second, args.check)
    solar(second, args.cache, args.check)
