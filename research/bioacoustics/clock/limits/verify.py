"""Reconcile aggregate coverage, paired outcomes and instrument controls offline."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUOYS = ("strict", "expanded", "followup", "followup_strict")
BIRDS = ("spain", "arctic", "new_plots")


def read(name, keys):
    table = {}
    with (ROOT / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream, strict=True):
            key = tuple(record.pop(field) for field in keys)
            assert all(key) and key not in table and None not in record, (name, key)
            values = {}
            for field, raw in record.items():
                if field == "supported" and not raw:
                    values[field] = None
                elif field.endswith("_seconds"):
                    values[field] = float(raw) if raw else None
                else:
                    values[field] = int(raw)
                    assert values[field] >= 0, (key, field)
            table[key] = values
    return table


def verify():
    if not __debug__:
        raise SystemExit("Run without -O so that verification remains enabled.")
    coverage = {key: row for (key,), row in read("coverage", ["sample"]).items()}
    assert set(coverage) == {"sao_jorge", *BUOYS, *BIRDS}
    outcomes = read("outcomes", ["sample", "rule", "score"])
    pairs = read("paired", ["sample", "rule", "reference", "comparison"])
    comparison_count = len(pairs)
    expected = set()
    for sample, design in coverage.items():
        n = design["queries"]
        assert n + design["empty"] == design["source_windows"] <= design["candidates"]
        assert sum(design[k] for k in ("one", "two", "three", "four_to_19", "at_least_20")) == n
        assert design["combinations"] == design["candidates"] * design["offsets"]
        rules = ["full", "split"]
        if sample == "sao_jorge":
            scores = ["distant", "broadband", "all", "local"]
            rules.append("unanimous")
        elif sample in BUOYS:
            scores = ["all", "broadband", "distant"]
        else:
            scores = ["cells", "broadband", "peak", "normalized", "band", "rotated", "mp3", "aligned"]
        for rule in rules:
            for score in scores:
                key = sample, rule, score
                expected.add(key)
                row = outcomes[key]
                assert row["queries"] == n
                assert sum(row[k] for k in ("exact", "wrong_recording", "wrong_offset", "declined")) == n
                assert max(row["source_removed"], row["group_removed"]) <= n
                if score == scores[0]:
                    continue
                reference = "mp3" if score == "aligned" else scores[0]
                pair = pairs.pop((sample, rule, reference, score))
                assert sum(pair.values()) == n
                assert pair["both_exact"] + pair["reference_only"] == outcomes[sample, rule, reference]["exact"]
                assert pair["both_exact"] + pair["comparison_only"] == row["exact"]
    assert set(outcomes) == expected and not pairs
    assert coverage["sao_jorge"]["at_least_20"] == 116
    fresh = coverage["followup"]
    assert fresh["one"] + fresh["two"] + fresh["three"] == 33
    for sample in BUOYS:
        for score in ("all", "broadband", "distant"):
            assert outcomes[sample, "split", score]["declined"] == coverage[sample]["queries"]
    for sample in BIRDS:
        row = outcomes[sample, "split", "cells"]
        assert 2 * row["exact"] < row["queries"]
        assert not row["wrong_recording"] and not row["wrong_offset"]
    for score in ("local", "distant", "all", "broadband"):
        split = outcomes["sao_jorge", "split", score]
        unanimous = outcomes["sao_jorge", "unanimous", score]
        for field in ("exact", "wrong_recording", "wrong_offset", "source_removed", "group_removed"):
            assert unanimous[field] <= split[field]
    local = outcomes["sao_jorge", "unanimous", "local"]
    assert (local["wrong_recording"], local["wrong_offset"]) == (4, 1)

    assisted = read("assisted", ["sample", "phase"])
    assert set(assisted) == {
        (s, phase) for s in BUOYS
        for phase in (("all",) if s.startswith("followup") else ("early", "later"))
    }
    for sample in BUOYS:
        rows = [r for (s, _), r in assisted.items() if s == sample]
        assert sum(r["queries"] for r in rows) == coverage[sample]["queries"]
        for r in rows:
            n = r["queries"]
            assert r["two_receivers"] + r["three_receivers"] == n
            assert r["both_exact"] + r["band_only"] + r["broadband_only"] + r["neither"] == n
            for score in ("band", "broadband"):
                assert sum(r[score + k] for k in ("_exact", "_wrong", "_tied")) == n
                assert r["both_exact"] + r[score + "_only"] == r[score + "_exact"]
    assert assisted["expanded", "early"] == assisted["strict", "early"]
    assert assisted["followup", "all"]["band_only"] == 9
    assert assisted["followup", "all"]["broadband_only"] == 10

    motion = read("motion", ["group", "score"])
    for score in ("band", "broadband"):
        for group, hours in (("selected", 4), ("same_dates", 44), ("other_dates", 144)):
            r = motion.pop((group, score))
            assert r["leads"] + r["lags"] <= r["beat_other_dates"] <= r["hours"] == hours
            if group == "selected":
                assert r["supported"] <= r["beat_other_dates"]
                assert -40 <= r["min_seconds"] <= r["max_seconds"] <= 40
                if score == "band":
                    assert (r["min_seconds"], r["max_seconds"], r["max_error_seconds"]) == (-19.3, -14.6, 1.8)
                    assert r["supported"] == r["hours"] == local["wrong_recording"]
                else:
                    assert r["supported"] == 0
            else:
                assert r["supported"] is None and all(v is None for k, v in r.items() if k.endswith("_seconds"))
                if group == "other_dates" and score == "band":
                    assert (r["leads"], r["lags"]) == (5, 21)
    assert not motion

    report = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
    for title, sample, score in (
        ("São Jorge, original", "sao_jorge", "distant"),
        ("São Jorge, all unmarked", "sao_jorge", "all"),
        ("São Jorge, adjacent", "sao_jorge", "local"),
        ("Spain", "spain", "cells"),
        ("Arctic", "arctic", "cells"),
        ("New Arctic plots", "new_plots", "cells"),
    ):
        r = outcomes[sample, "split", score]
        cols = ("queries", "exact", "wrong_recording", "wrong_offset", "declined")
        line = " | ".join(str(r[k]) for k in cols)
        assert f"| {title} | {line} |" in report
    for title, sample, phase in (
        ("Initial, strict headers", "strict", "later"),
        ("Initial, expanded", "expanded", "later"),
        ("Six more dates", "followup", "all"),
        ("Same follow-up, strict headers", "followup_strict", "all"),
    ):
        r = assisted[sample, phase]
        assert f"| {title} | {r['queries']} | {r['band_exact']} | {r['broadband_exact']} |" in report
    print(
        f"Verified {len(coverage)} samples, {len(outcomes)} search summaries, "
        f"{comparison_count} paired comparisons, {len(assisted)} assisted comparisons and motion controls."
    )


if __name__ == "__main__":
    verify()
