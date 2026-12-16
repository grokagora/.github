"""Audit the published clock scores and counts offline. Use gap_replay.py to rerun the search."""

import csv
import hashlib
import struct
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BINS = 708
RECORDINGS = 1113


def table(name):
    with (ROOT / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def score(pattern, ranks, offset):
    line = ranks[offset:] + ranks[:offset]
    marked = [j for j, char in enumerate(pattern) if char == "1"]
    reference = [
        j for j in range(BINS) if pattern[j - 1] == pattern[j] == pattern[(j + 1) % BINS] == "0"
    ]
    hits = sum(line[j] for j in marked)
    background = sum(line[j] for j in reference)
    return len(reference) * hits - len(marked) * background


def check_scores(patterns, answers, original):
    catalogue = table("candidates")
    order = [int(row["source_index"]) for row in table("order")]
    ranks = list(struct.iter_unpack("<708H", (ROOT / "ranks.bin").read_bytes()))
    assert len(catalogue) == len(ranks) == RECORDINGS
    assert len({row["sha256"] for row in catalogue}) == RECORDINGS
    assert sorted(order) == list(range(RECORDINGS))
    expected = list(range(1, 2 * BINS, 2))
    assert all(sorted(row) == expected for row in ranks)

    clock = [
        row
        for row in table("clock")
        if (row["method"], row["rule"], row["variant"]) == ("band", "matched", "original")
    ]
    assert len(clock) == len(answers) == len(patterns) == 81
    assert sum(int(row["invariant"]) for row in clock) == 17
    results = Counter()
    for i, row in enumerate(clock):
        source, shift = answers[i]
        index = order[source]
        assert int(row["index"]) == int(catalogue[index]["index"]) == index
        assert row["deployment"] == catalogue[index]["deployment"]
        pattern = patterns[i]
        assert len(pattern) == BINS and set(pattern) == {"0", "1"}
        marks = pattern.count("1")
        assert marks == int(row["marked"])
        target = score(pattern, ranks[source], shift)
        assert target == int(row["joint_target_score"])
        winner = original[i]
        best = score(pattern, ranks[int(winner["winner"])], int(winner["offset"]))
        assert best == max(target, int(row["joint_other_best"]))
        hit = target == best
        assert hit == (row["joint_last"] == "1") == (row["joint_first"] == "1")
        assert float(winner["exact"]) == float(row["joint_top1"]) == float(row["hour_top1"]) == hit
        group = "20+" if marks >= 20 else "5-19" if marks >= 5 else "1-4"
        results[group, hit] += 1
    assert results == {
        ("20+", True): 31,
        ("20+", False): 13,
        ("5-19", True): 2,
        ("5-19", False): 12,
        ("1-4", False): 23,
    }


def verify():
    if not __debug__:
        raise SystemExit("Run without -O to enable consistency checks.")
    digest = hashlib.sha256()
    for name in (
        "answers.csv",
        "candidates.csv",
        "clock-summary.csv",
        "clock.csv",
        "order.csv",
        "patterns.txt",
        "ranks.bin",
        "replay.csv",
        "summary.csv",
    ):
        digest.update((ROOT / name).read_bytes())
    assert digest.hexdigest() == "9f734cb6f8dddc5c02f17ac66f020b1611656b2061d6c375520745fb86c0e7db"
    patterns = (ROOT / "patterns.txt").read_text().splitlines()
    marks = [p.count("1") for p in patterns]
    assert sum(marks) == 5125
    answers = [(int(r["recording"]), int(r["shift"])) for r in table("answers")]
    assert len({r for r, _ in answers}) == 81
    assert all(0 <= r < RECORDINGS and 0 < s < BINS for r, s in answers)
    replay = table("replay")
    indexed = {(int(r["draw"]), int(r["query"])): r for r in replay}
    assert len(replay) == len(indexed) == 101 * 81
    check_scores(patterns, answers, [indexed[-1, i] for i in range(81)])
    hits = [0] * 100
    unchanged = [0] * 100
    for draw in range(-1, 100):
        for i, answer in enumerate(answers):
            row = indexed[draw, i]
            winner, offset = int(row["winner"]), int(row["offset"])
            assert 0 <= winner < RECORDINGS and 0 <= offset < BINS
            assert int(row["marks"]) == marks[i]
            assert float(row["hour"]) == (winner == answer[0])
            if draw == -1:
                assert float(row["exact"]) == ((winner, offset) == answer)
                continue
            assert row["exact"] == "" and row["unchanged"] in {"0", "1"}
            if winner == answer[0]:
                assert marks[i] >= 20
                hits[draw] += 1
            if row["unchanged"] == "1":
                assert marks[i] < 20
                unchanged[draw] += 1
    assert Counter(hits) == {0: 59, 1: 40, 2: 1}
    assert sum(unchanged) == 1396
    print("Exact recording and shift 33/81, including 31/44 dense patterns.")
    print("Shuffled recording hits across 100 runs averaged 0.42, maximum 2.")


if __name__ == "__main__":
    verify()
