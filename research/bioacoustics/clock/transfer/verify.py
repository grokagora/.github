"""Verify the recording and source-withdrawal counts without numerical dependencies."""

import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / f"{name}.csv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def verify():
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    assert (
        sha256((ROOT / "hours.npz").read_bytes()).hexdigest()
        == "2913947d01c113eee43b7f2bbf853806dfb0d40decf9622841b610f50b4186a5"
    )
    rows = read("decisions")
    assert (
        len(rows)
        == len({(r["archive"], r["query"], r["present"], r["rule"]) for r in rows})
        == 2118
    )
    for name in ("all", "dense"):
        subset = [r for r in rows if name == "all" or int(r["marks"]) >= 20]
        counts = Counter(
            (r["archive"], r["present"], r["rule"], r["outcome"]) for r in subset
        )
        for r in read(name):
            for outcome in ("correct", "wrong", "tie", "abstain"):
                assert counts.pop(
                    (r["archive"], r["present"], r["rule"], outcome), 0
                ) == int(r.get(outcome, 0))
        assert not counts
    replay = {(r["query"], r["rule"]): r for r in read("expected")}
    assert len(replay) == 261 * 5
    total = Counter()
    for r in rows:
        if r["archive"] == "array":
            continue
        rule = {"split": "20261219", "unanimous": "strict", "forced": "whole"}[
            r["rule"]
        ]
        check = replay[r["query"], rule]
        assert (check["target"], check["offset"]) == (r["target"], r["shift"])
        here = r["present"] == "True"
        pick = (
            (check["present"], check["shift"])
            if here
            else (check["missing"], check["withheld_shift"])
        )
        if pick[0] == "-1":
            assert r["outcome"] == ("tie" if rule == "whole" else "abstain")
        else:
            assert pick == (r["first_record"], r["first_offset"])
            assert (r["outcome"] == "correct") == (
                here and pick == (r["target"], r["shift"])
            )
        if r["rule"] == "split":
            total[here, r["outcome"]] += 1
            if not here and pick[0] != "-1":
                assert (r["query"], pick) == ("96", ("1613", "126"))
    assert total == {
        (True, "correct"): 83,
        (True, "abstain"): 178,
        (False, "wrong"): 1,
        (False, "abstain"): 260,
    }
    tests = [r for r in read("outcomes") if r["method"] == "band"]
    assert len(tests) == 95 and len(read("sources")) == 95
    selected = [r for r in tests if r["query"] == "96"]
    assert len({r["site"] for r in selected}) == 5
    assert all(
        r["first"] == r["tied_hours"] == r["tied_phases"] == "1" and r["lag_s"] == "10"
        for r in selected
    )
    for source, expected, n in (("AXBA1", 29, 40), ("HYSB1", 5, 55)):
        group = [r for r in tests if r["origin"] == source]
        assert (
            len(group) == n and sum(float(r["hour_credit"]) for r in group) == expected
        )
    lags = [
        float(r["lag_s"])
        for r in read("timing")
        if r["channel"] == "EHZ" and r["window"] == "-1"
    ]
    assert sorted(lags) == [7.1, 7.4, 8.2, 8.2, 9.4]
    print(
        "Verified 83 accepted pairs, one false match after removal, and 95 station tests."
    )


if __name__ == "__main__":
    verify()
