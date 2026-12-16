"""Audit where the fixed-cost October selections land, without retraining."""

import argparse
import csv
from pathlib import Path

import numpy as np

from audit_pooled import (
    CLIP,
    HOUR,
    HOURS,
    W,
    evaluate,
    hash_of,
    rank,
    references,
    scores,
)
from pooled_days import selections


def keys(values):
    original = {}
    for (pct, allocation, method), mask in rank(values):
        if pct != 10:
            continue
        if allocation == method:
            original[method, 744] = mask
        elif allocation == "file":
            original[method, 1] = mask
        elif allocation == "context" and method in ("bits", "density"):
            original["context_" + method, 744] = mask
    for name, hours, pct, mask in selections(values):
        if pct != 10 or hours not in (1, 6, 24, 744):
            continue
        assert np.array_equal(mask, original.setdefault((name, hours), mask))
    return original


def distribution(root, masks, left, right):
    src = left // HOUR
    n = np.bincount(src, minlength=HOURS)
    marked = n > 0
    assert marked.sum() == 80
    lo, hi = left // CLIP, (right - 1) // CLIP
    hours = {}
    for key, mask in masks.items():
        slots = mask.reshape(HOURS, 720).sum(1)
        hits = np.array([mask[i : j + 1].any() for i, j in zip(lo, hi, strict=True)])
        center = mask[(left + right) // (2 * CLIP)]
        assert np.all(hits[center])
        hours[key] = (
            slots,
            np.bincount(src[hits], minlength=HOURS),
            np.bincount(src[center], minlength=HOURS),
        )
    with (root / "october-hours.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        fields = [
            f"{method}_{block}h_{col}"
            for method, block in hours
            for col in ("slots", "any", "center")
        ]
        writer.writerow(["date", "hour_utc", "marks", *fields])
        for h in range(HOURS):
            day, hour = divmod(h, 24)
            writer.writerow(
                [
                    f"2022-10-{day + 1:02}",
                    hour,
                    n[h],
                    *(v[h] for triple in hours.values() for v in triple),
                ]
            )
    with (root / "october-exposure.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "method",
                "hours",
                "selected",
                "in_marked_hours",
                "marked_hours_skipped",
                "in_marked_dates",
                "any",
                "center",
                "random_given_hours",
                "sha256",
            ]
        )
        for (method, block), mask in masks.items():
            slots, hits, center = hours[method, block]
            counts, expected = evaluate(left, right, mask)
            assert (
                hits.sum() == counts["any"].sum()
                and center.sum() == counts["center"].sum()
            )
            selected = slots[marked].sum()
            skipped = (slots[marked] == 0).sum()
            on_dates = slots.reshape(31, 24)[marked.reshape(31, 24).any(1)].sum()
            writer.writerow(
                [
                    method,
                    block,
                    mask.sum(),
                    selected,
                    skipped,
                    on_dates,
                    hits.sum(),
                    center.sum(),
                    f"{expected.sum():.9f}",
                    hash_of(mask),
                ]
            )
            if block == 744:
                print(
                    method,
                    "marked hours",
                    selected,
                    "of",
                    W * marked.sum(),
                    "skipped",
                    skipped,
                    "any",
                    hits.sum(),
                )
    return n, hours


def omissions(root, marks, hours):
    n = marks.reshape(31, 24).sum(axis=1)
    with (root / "october-omissions.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "method",
                "hours",
                "omitted_date",
                "remaining_marks",
                "remaining_slots",
                "any",
                "fraction",
                "ratio_to_same_rule_hourly",
                "ratio_to_pooled_bits",
                "ratio_to_pooled_context",
            ]
        )
        for (method, block), (slots, hits, _) in hours.items():
            for day in np.flatnonzero(n):
                remain = np.arange(HOURS) // 24 != day
                total = marks[remain].sum()
                found = hits[remain].sum()
                hourly = hours[method.removeprefix("context_"), 1][1][remain].sum()
                fixed = hours["bits", 744][1][remain].sum()
                context = hours["context", 744][1][remain].sum()
                writer.writerow(
                    [
                        method,
                        block,
                        f"2022-10-{day + 1:02}",
                        total,
                        slots[remain].sum(),
                        found,
                        *(f"{found / x:.9f}" for x in (total, hourly, fixed, context)),
                    ]
                )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("labels", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    masks = keys(scores(args.index, args.predictions))
    left, right = references(args.labels)
    marks, hours = distribution(args.output, masks, left, right)
    omissions(args.output, marks, hours)
