"""Recompute the day-rank pairing and evaluate the frozen S15 comparison."""

import csv
import hashlib
import runpy
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
LOCKS = {
    "sample.csv": "a7cb71270ebb43ae5180cb4e82a57fa3fd723133dc23c914127c23e24dac74f1",
    "protocol.md": "2903e3c441774411ecc063b256a242df8964b8ee2817749740fd7b6377319bda",
    "plan.py": "761dcf24589bb26725e0b8189e70632eb88a37c8e429a124170e757caa96e3c2",
    "validation.csv": "46328ee1c4231b07c2c4f9d632386f8f66d6c80a66089db6738062f6be23082b",
    "may.csv": "c161a6cdb533203111d63f72caeaf02e1d3a10760d6bf97e93c2c84cd6947aa5",
    "contrast.csv": "1bdf93a90f9de4eeae5bc369d4f2cfe2b21f317b3add68d2be86d897126395be",
    "paired.py": "092b0a61a44d7c464f4aa76a0f4facd8e80df79341249c7b3772bb0ada159e0c",
    "paired.md": "fef9bb0a69bee66020193b202562da92cd7415b991a7a1a949647eee02512f46",
    "paired.csv": "caeaa4f5e307316d695256a51a74832833584d373ca56852c26b9818e27fc4cb",
    "table_a1.csv": "167c468e6e890fcabaf715d70dedd5111df500650e1557b85ae13035431f91db",
}


def rows(name):
    with (HERE / name).open() as source:
        return list(csv.DictReader(source))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_table():
    for name, digest in LOCKS.items():
        require(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name)
    audit = runpy.run_path(str(HERE / "audit.py"))
    times, labels = audit["PLAN"]["groups"](audit["read_source"]())
    capacity = sum(min(len(v), len(labels[d])) for d, v in times.items())
    require(capacity == 9994, "Maximum same-day pairs")
    for name, data in audit["tables"]():
        require((HERE / name).read_text() == data, name)
    windows = rows("crosswalk.csv")
    require(len(windows) == 10060, "Timestamp count")
    require(sum(w["start_utc"][:10] != w["nominal_day"] for w in windows) == 7995, "Dates")
    paired = [r for r in windows if r["label_row"]]
    require(len(paired) == len({r["label_row"] for r in paired}) == 8944, "Unique assignments")
    require(sum(w["start_row"] != w["label_row"] for w in paired) == 8880, "Shifted rows")
    require(sum(w["proposed_type"] != w["nominal_type"] for w in paired) == 6221, "Changed types")
    require(sum(w["n_labels"] == w["n_windows"] for w in windows) == len(paired), "Join rule")
    for i in range(9430, 9530):
        require(windows[i]["start_utc"][:10] == windows[i+15]["nominal_day"], "Hundred-row offset")
    for w in windows:
        if w["start_utc"].startswith("1977-05-28"):
            require(int(w["label_row"]) == int(w["start_row"])+15, "May displacement")
    timing = rows("timing.csv")
    require(len(timing) == 19 and min(int(r["old_window_s"]) for r in timing) > 0, "Original timings")
    gaps = [int(r["new_window_s"]) for r in timing if r["new_window_s"]]
    require(len(gaps) == 18 and gaps.count(0) == 14, "Rejoined timings")
    require(sorted(g for g in gaps if g) == [166, 236, 268, 678], "Missed start times")
    may = rows("may.csv")
    require(len(may) == 6 and all(int(r["frames"]) > 0 for r in may), "May pilot coverage")
    levels = {x["day"]: (Decimal(x["db4"])+Decimal(x["db8"]))/2 for x in may if x["window"] == "9453"}
    require(round(levels["1977-148"], 2) == Decimal("28.27"), "May 28")
    require(round(levels["1977-146"], 2) == Decimal("31.79"), "May 26")
    print("7,995 calendar conflicts. 8,944 proposed pairs, 6,221 changed types, 1,116 withheld.")
    print("Type 7 windows containing the reported start, original 0/19, proposed 14/18.")


def check_spectra():
    sample = rows("sample.csv")
    outcomes = rows("validation.csv")
    require(len(sample) == len(outcomes) == len({r["day"] for r in sample}) == 40, "Sample")
    require(Counter(r["proposed"] for r in sample) == {"2": 20, "3": 20}, "Balance")
    scores = {"2": [], "3": []}
    for r, obs in zip(sample, outcomes, strict=True):
        day = r["day"]
        require(day == obs["day"] and {r["proposed"], r["original"]} == {"2", "3"}, day)
        if obs["status"] == "unavailable":
            require(not any(obs[f] for f in ("peak4_db", "peak8_db", "day_frames")), day)
            continue
        for channel in ("shz", "att"):
            require(len(bytes.fromhex(obs[channel + "_sha256"])) == 32, day)
        count = (int(r["end_s"])-int(r["begin_s"]))//10
        a, b = int(obs["day_frames"]), int(obs["window_frames"])
        require(0 <= b <= count and b <= a <= 8640, day)
        if 2*b < count or a < 4320:
            require(obs["status"] == "gaps", day)
            continue
        diff = Decimal(obs["peak4_db"]) - Decimal(obs["peak8_db"])
        require(obs["status"] == "ok" and diff.is_finite(), day)
        scores[r["proposed"]].append(diff)
    a, b = scores.values()
    require(min(len(a), len(b)) >= 16, "Insufficient retained days")
    wins = sum((x > y) + 0.5*(x == y) for x in a for y in b)
    total = len(a)*len(b)
    print(f"Usable days {len(a)} and {len(b)}, median contrasts {median(a):.3f} and {median(b):.3f} dB")
    print(f"Proposed {wins:g}/{total} = {wins/total:.4f}, original {total-wins:g}/{total} = {1-wins/total:.4f}")
    require((len(a), len(b), wins) == (19, 20, 341), "Contrast result")


def check_pairs():
    model = runpy.run_path(str(HERE / "paired.py"))
    plan = model["PLAN"]
    data = model["sample"]()
    require(plan["table"](plan["FIELDS"], data) == (HERE / "paired.csv").read_text(), "Pair selection")
    require(len(data) == 48, "Pair count")
    chosen = {r["day"] for r in rows("sample.csv")}
    trials = defaultdict(dict)
    hashes = {}
    windows = defaultdict(dict)
    for pair, obs in zip(data, rows("contrast.csv"), strict=True):
        day, key, _, a, b, _, label = pair
        require(day not in chosen and day == obs["day"] and key == obs["window_id"], day)
        digest = (obs["shz_sha256"], obs["att_sha256"])
        require(all(len(bytes.fromhex(d)) == 32 for d in digest), day)
        require(hashes.setdefault(day, digest) == digest, day)
        n, m = int(obs["day_frames"]), int(obs["window_frames"])
        count = (b-a)//10
        require(0 <= m <= count and m <= n <= 8640, day)
        if n < 4320 or 2*m < count:
            require(obs["status"] == "gaps", day)
            continue
        score = Decimal(obs["peak4_db"]) - Decimal(obs["peak8_db"])
        require(score.is_finite() and obs["status"] == "ok" and label not in trials[day], day)
        trials[day][label] = score
        windows[day][label] = (a, b-a)
    valid = [v for v in trials.values() if set(v) == {"1", "2"}]
    require(len(valid) >= 20, "Insufficient paired days")
    deltas = [v["2"]-v["1"] for v in valid]
    wins = sum((x > 0) + 0.5*(x == 0) for x in deltas)
    require((len(valid), wins) == (24, 20), "Same-day comparison")
    print(f"Same-day wins {wins:g}/{len(valid)}. Median difference {median(deltas):.3f} dB")
    check_order_and_duration(trials, windows)


def check_order_and_duration(trials, windows):
    counts = defaultdict(list)
    for day, scores in trials.items():
        start1, length1 = windows[day]["1"]
        start2, length2 = windows[day]["2"]
        win = scores["2"] > scores["1"]
        counts["earlier" if start2 < start1 else "later"].append(win)
        if length2 == length1:
            counts["equal"].append(win)
        else:
            counts["shorter" if length2 < length1 else "longer"].append(win)
    observed = {key: (sum(v), len(v)) for key, v in counts.items()}
    require(observed == {"earlier": (5, 6), "later": (15, 18), "shorter": (12, 14),
                         "equal": (2, 3), "longer": (6, 7)}, "Post hoc timing checks")
    print("Post hoc Type 2 wins by start and duration", observed)


if __name__ == "__main__":
    check_table()
    check_spectra()
    check_pairs()
