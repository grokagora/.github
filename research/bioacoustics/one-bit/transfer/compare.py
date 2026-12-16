"""Compare independently counted outcomes with the multisite grade table."""

import csv
import sys
from pathlib import Path


def load(path, group):
    with Path(path).open() as f:
        rows = list(csv.DictReader(f))
    keyed = {(r[group], r["method"], r["budget"]): r for r in rows}
    assert len(keyed) == len(rows) == 756
    return keyed


def verify(recount, original):
    check = load(recount, "name")
    result = load(original, "scope")
    assert set(check) == set(result)
    mapping = {"dates": "marked_dates", "slots": "selected", "both": "shared_bits"}
    for key, row in check.items():
        ref = result[key]
        for field in (
            "marks",
            "dates",
            "slots",
            "any",
            "half",
            "center",
            "complete",
            "both",
        ):
            assert row[field] == ref[mapping.get(field, field)], (key, field, row, ref)
        assert abs(float(row["expected"]) - float(ref["expected"])) < 5.1e-10, (
            key,
            row,
            ref,
        )
    print(f"All {len(check)} groups match the original counts and expectations.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    verify(*sys.argv[1:])
