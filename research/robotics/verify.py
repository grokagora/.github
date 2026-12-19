"""Recompute the clearance audit, matched lift comparison and load sensitivity."""
import csv
from decimal import Decimal
from itertools import product
from pathlib import Path


ROOT = Path(__file__).parent
RULES = {"fixed": "Fixed margin", "local": "Two nearest heights in the same layout", "tree": "Learned decision tree"}


def read(name):
    with (ROOT / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def total(rows, key):
    return sum(int(row[key]) for row in rows)


def mean(rows, key, n):
    return sum(Decimal(row[key]) for row in rows) / n


def check_line(report, *cells):
    line = "| " + " | ".join(map(str, cells)) + " |"
    if line not in report:
        raise ValueError(f"Missing result {line}")


def clearance(report):
    old = read("clearance.csv")
    audit = read("contact-audit.csv")
    travel = read("travel.csv")
    if len(old) != 12 or len({Decimal(row["height_cm"]) for row in old}) != 12:
        raise ValueError("Expected 12 different heights")
    for before, after in zip(old, audit, strict=True):
        if before["height_cm"] != after["height_cm"]:
            raise ValueError("Mismatched heights")
        for row in (before, after):
            if int(row["cases"]) != 6 or int(row["within_target_runs"]) != 18:
                raise ValueError("Expected six placements and all runs within tolerance")
            fixed, local, tree = (int(row[key + "_contacts"]) for key in RULES)
            missed = 6 - int(row["jointly_clean"])
            if fixed or min(local, tree) < 0 or not max(local, tree) <= missed <= min(6, local + tree):
                raise ValueError(f'Inconsistent paired counts at {row["height_cm"]} cm')
        extra = [int(after[k + "_contacts"]) - int(before[k + "_contacts"]) for k in RULES]
        if min(extra) < 0 or sum(extra) != int(after["missed_at_25_hz"]):
            raise ValueError("Invalid contact audit")
    if len(travel) != 2 or {row["layout"] for row in travel} != {"straight", "diagonal"}:
        raise ValueError("Expected both layouts")
    if total(audit, "missed_at_25_hz") != 42 or total(travel, "jointly_clean") != 36:
        raise ValueError("Check added contacts and paired travel")

    for key, name in RULES.items():
        sampled = total(old, key + "_contacts")
        full = total(audit, key + "_contacts")
        check_line(report, name, f"{72-sampled}/72", f"{72-full}/72", full, full - sampled)
    for hz, counts, paths, shared, saving in [(25, old, old, 61, "0.262"), (500, audit, travel, 36, "0.042")]:
        if total(counts, "jointly_clean") != shared:
            raise ValueError("Check the denominator for paired distances")
        fixed, local, tree = (mean(paths, k + "_total_cm", shared) for k in RULES)
        if f"{fixed - tree:.3f}" != saving:
            raise ValueError("Check the tree saving before rounding")
        check_line(report, f"{hz} Hz", shared, f"{fixed:.3f} cm", f"{local:.3f} cm", f"{tree:.3f} cm")


def waypoints(report):
    rows = read("waypoints.csv")
    heights = {Decimal(row["height_cm"]) for row in rows}
    if len(rows) != 16 or len(heights) != 8:
        raise ValueError("Expected eight heights and two readings")
    for error, label in [("0", "Exact"), ("5", "5 mm low")]:
        group = [r for r in rows if r["under_mm"] == error]
        if len(group) != 8 or {Decimal(r["height_cm"]) for r in group} != heights:
            raise ValueError("Expected matched heights")
        for row in group:
            if any(int(row[k]) != 12 for k in ("pairs", "vertical_clean", "forward_clean", "forward_shorter")):
                raise ValueError("Check paired outcomes")
        pairs = total(group, "pairs")
        vertical, forward = (mean(group, k + "_total_cm", pairs) for k in ("vertical", "forward"))
        v_peak, f_peak = (mean(group, k + "_peak_sum_m_s", pairs) for k in ("vertical", "forward"))
        if vertical - forward < Decimal("0.5") or not 0 < v_peak < f_peak:
            raise ValueError("Check the path threshold and speed trade-off")
        check_line(report, label, f"{pairs}/{pairs}", f"{vertical:.2f} cm", f"{forward:.2f} cm",
                   f"{vertical - forward:.2f} cm", f"{v_peak:.3f} / {f_peak:.3f} m/s")


def grip():
    rows = read("grip.csv")
    settings = set(product(("1", "2", "4"), ("0.25", "0.5", "1"), ("0", "150", "300"), ("0.4", "0.85")))
    passed = 0
    outcomes = ("both_clean", "forward_only", "vertical_only", "both_failed")
    for row in rows:
        key = tuple(row[k] for k in ("mass_kg", "grip_mu", "force_n", "command_limit"))
        settings.remove(key)
        counts = [int(row[k]) for k in outcomes]
        if int(row["pairs"]) != 96 or min(counts) < 0 or sum(counts) != 96:
            raise ValueError(f"Inconsistent outcomes for {key}")
        if int(row["forward_shorter"]) != counts[0]:
            raise ValueError(f"Check distances on jointly clean pairs for {key}")
        for motion, failures in [("vertical", counts[1] + counts[3]), ("forward", counts[2] + counts[3])]:
            if not 0 <= int(row[motion + "_contacts"]) <= failures:
                raise ValueError(f"Impossible contact count for {key}")
        if counts[0] == 96:
            saved = [Decimal(row[k + "_saved_total_cm"]) / 48 for k in ("exact", "low")]
            passed += min(saved) >= Decimal("0.5")
    if settings or passed != 12 or [total(rows, k) for k in outcomes] != [1834, 226, 29, 3095]:
        raise ValueError("Check the 54 settings and matched outcomes")
    if (total(rows, "vertical_contacts"), total(rows, "forward_contacts")) != (2356, 2590):
        raise ValueError("Check the contact totals")


if __name__ == "__main__":
    report = (ROOT / "README.md").read_text(encoding="utf-8")
    clearance(report)
    waypoints(report)
    grip()
    print("Verified 216 runs at two sampling rates, 192 matched lift pairs and 54 load and grip settings")
