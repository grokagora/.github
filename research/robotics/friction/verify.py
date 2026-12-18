"""Recompute the friction comparison from the published groups of 96 starts."""
import csv
from pathlib import Path


def check():
    root = Path(__file__).parent
    with (root / "summary.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    report = (root / "README.md").read_text(encoding="utf-8")
    fields = ("under_mm", "grip_mu", "force_n", "cone", "step_ms", "impratio", "source", "policy")
    groups = {tuple(row[k] for k in fields): row for row in rows}
    if len(rows) != 84 or len(groups) != 84:
        raise ValueError("Expected 84 distinct conditions")

    encoder_runs = 0
    for key, row in groups.items():
        n, clean, misses, contacts, both, wins, losses = (
            int(row[k]) for k in ("n", "clean", "misses", "contacts", "both", "wins_vs_short", "losses_vs_short")
        )
        if n != 96 or not 0 <= both <= min(misses, contacts):
            raise ValueError(f"Inconsistent contact and target counts for {key}")
        if clean < 0 or clean != n - misses - contacts + both:
            raise ValueError(f"Incorrect clean count for {key}")
        short = int(groups[(*key[:-1], "short")]["clean"])
        if clean - short != wins - losses or not 0 <= wins <= n - short or not 0 <= losses <= short:
            raise ValueError(f"Invalid paired outcomes for {key}")
        if row["policy"] == "encoder":
            timer = groups[(*key[:-1], "middle" if row["force_n"] == "150" else "short")]
            if any(row[k] != timer[k] for k in row if k != "policy"):
                raise ValueError(f"Finger feedback differs from its fixed timer for {key}")
            encoder_runs += n
    if encoder_runs != 1536:
        raise ValueError("Expected 1,536 runs using finger feedback")

    scores = {}
    for policy, duration in (("short", 240), ("middle", 320), ("long", 400)):
        counts = []
        for reading in ("0", "5"):
            for cone in ("pyramidal", "elliptic"):
                row = groups[reading, "0.5", "150", cone, "2", "1", "live", policy]
                if float(row["grasp_ms"]) != duration:
                    raise ValueError(f"Check the {policy} grasp duration")
                counts.append(int(row["clean"]))
                strong = groups[reading, "1", "300", cone, "2", "1", "live", policy]
                if int(strong["clean"]) != 96:
                    raise ValueError("Check the stronger grip control")
        line = f"| {duration / 1000:.2f} s | " + " | ".join(map(str, counts)) + " |"
        if line not in report:
            raise ValueError(f"Missing result {line}")
        scores[policy] = counts

    for offset in (0, 2):
        short, long = scores["short"], scores["long"]
        gap = long[offset + 1] - long[offset]
        gain = gap - (short[offset + 1] - short[offset])
        if gap * 100 <= 50 * 96 or gain * 100 <= 25 * 96:
            raise ValueError("The comparison missed a planned threshold")
        if f"**{100 * gain / 96:.2f} percentage points**" not in report:
            raise ValueError("Check the reported difference in gains")
    for reading in ("0", "5"):
        for cone, other in (("pyramidal", "elliptic"), ("elliptic", "pyramidal")):
            for source in ("live", other):
                row = groups[reading, "0.5", "150", cone, "2", "1", source, "long"]
                if int(row["contacts" if cone == "pyramidal" else "clean"]) != 96:
                    raise ValueError(f"Check the 0.40 s comparison for {cone} using {source} commands")
    print("Verified 8,064 simulated runs, both friction contrasts and 1,536 timer comparisons")


if __name__ == "__main__":
    check()
