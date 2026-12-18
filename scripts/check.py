"""Validate references and replay the research tables offline."""

import csv
import math
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/grokagora/.github"
RAW = "https://raw.githubusercontent.com/grokagora/.github/main/"


def check_links():
    for page in ROOT.rglob("*.md"):
        if ".git" in page.parts or ".venv" in page.parts:
            continue
        content = page.read_text(encoding="utf-8")
        links = re.findall(r"\]\(([^)\s]+)\)", content)
        links.extend(re.findall(r'<(?:source|img)\b[^>]*\bsrc(?:set)?="([^"]+)"', content))
        for link in links:
            base = page.parent
            for prefix in (RAW, REPO + "/blob/main/", REPO + "/tree/main/"):
                if link.startswith(prefix):
                    base = ROOT
                    link = link[len(prefix):]
                    break
            if link.startswith(REPO + "/issues/new?template="):
                base = ROOT / ".github/ISSUE_TEMPLATE"
                link = link.split("=", 1)[1]
            url = urlsplit(link)
            if url.scheme in {"https", "mailto"} or link.startswith("#"):
                continue
            path = (base / unquote(url.path)).resolve()
            if url.scheme or url.netloc or not path.is_relative_to(ROOT) or not path.exists():
                raise ValueError(f"{page.relative_to(ROOT)} links to invalid target {link}")


def check_diagrams():
    for path in (ROOT / "assets").glob("*.svg"):
        svg = ET.parse(path).getroot()
        for tag in ("title", "desc"):
            if not svg.findtext(f"{{*}}{tag}", "").strip():
                raise ValueError(f"{path.name} needs a {tag}")
        for element in svg.iter():
            if element.tag.split("}")[-1] in {"script", "foreignObject"}:
                raise ValueError(f"Unexpected active content in {path.name}")
            for name, value in element.attrib.items():
                attr = name.split("}")[-1].lower()
                if attr.startswith("on") or (attr == "href" and not value.startswith("#")):
                    raise ValueError(f"Unexpected {attr} in {path.name}")


def check_trials():
    pairs = defaultdict(list)
    seeds = set()
    hits = contacts = 0
    with (ROOT / "research/trials.csv").open(newline="", encoding="utf-8") as source:
        for i, row in enumerate(csv.DictReader(source), start=2):
            name = row["comparison"]
            seed = int(row["seed"])
            if not name or seed in seeds or int(row["trial"]) != len(pairs[name]) + 1:
                raise ValueError(f"Invalid trial or duplicate seed on row {i}")
            seeds.add(seed)
            scores = []
            for side in ("baseline", "candidate"):
                error = float(row[f"{side}_final_error_cm"])
                contact = int(row[f"{side}_contact_sample"])
                if not math.isfinite(error) or error < 0 or contact not in (0, 1):
                    raise ValueError(f"Invalid {side} measurement on row {i}")
                clean = error < 5 and not contact
                if int(row[f"{side}_clean"]) != clean:
                    raise ValueError(f"Incorrect {side} score on row {i}")
                hits += error < 5
                contacts += contact
                scores.append(clean)
            pairs[name].append(scores)

    report = (ROOT / "research/README.md").read_text(encoding="utf-8")
    expected = []
    for name, trials in pairs.items():
        total = len(trials)
        baseline, candidate = map(sum, zip(*trials))
        expected.append(f"| {name} | {baseline}/{total} | {candidate}/{total} |")
    table = re.findall(r"^\| .+? \| \d+/\d+ \| \d+/\d+ \|$", report, re.M)
    if not expected or table != expected:
        raise ValueError("Placement table differs from the trial data\n" + "\n".join(expected))

    calibration = pairs["Reference calibration"]
    for layout in ("research-workflow.svg", "research-workflow-mobile.svg"):
        diagram = ET.parse(ROOT / "assets" / layout)
        for group, label, scores in zip(("raw-trials", "calibrated-trials"),
                                        ("baseline", "candidate"), zip(*calibration)):
            marks = diagram.findall(f".//*[@id='{group}']/{{*}}use")
            total = diagram.findtext(f".//*[@id='{label}']")
            expected_marks = ["#clean" if clean else "#contact" for clean in scores]
            if [m.get("href") for m in marks] != expected_marks or total != f"{sum(scores)}/{len(scores)}":
                raise ValueError(f"{layout} differs from the {label} calibration trials")

    runs = 2 * len(seeds)
    profile = (ROOT / "profile/README.md").read_text(encoding="utf-8")
    if f"**{hits} of {runs} runs**" not in profile or f"**{contacts} runs**" not in profile:
        raise ValueError("Update the profile totals to match the measurements")
    print(f"Checked {runs} runs, {hits} on target, {contacts} with contact")


def check_orbit_tests():
    base = ROOT / "research/astronomy/independent"
    subprocess.run([sys.executable, "-I", base / "nights/check.py"], check=True)
    subprocess.run([sys.executable, "-I", base / "late/check.py"], check=True)
    subprocess.run([sys.executable, "-I", base / "late/ztf/exchange/check.py"], check=True)
    subprocess.run([sys.executable, "-I", base / "nights/deblend/check.py"], check=True)

    subprocess.run([sys.executable, "-I", base / "late/ztf/motion/check.py"], check=True)

    def records(path):
        with (base / path).open(newline="", encoding="utf-8") as stream:
            return list(csv.DictReader(stream))

    trials = records("c024/trials.csv")
    passed = [(r["east"], r["north"]) for r in trials if r["outcome"] == "pass"]
    if len(trials) != 289 or passed != [("0", "0")]:
        raise ValueError("C024 control counts changed")
    target, = [r for r in trials if r["outcome"] == "pass"]
    if round(float(target["motion_error"]), 3) != 0.056:
        raise ValueError("C024 displacement changed")

    for path, key, n, expected in (("strips", ("strip",), 21, "1"),
                                   ("october", ("east", "north"), 121, "0")):
        grid = records(f"c023/{path}.csv")
        center, = [r for r in grid if all(r[k] == "0" for k in key)]
        if len(grid) != n or center["passed"] != expected:
            raise ValueError(f"C023 {path} test changed")

    for candidate, n in (("C023", 22), ("C024", 14)):
        tracks = [r for r in records("ps1/tracks.csv") if r["candidate"] == candidate]
        best = max(tracks, key=lambda row: float(row["score"]))
        if len(tracks) != 41 or best["cross_arcsec"] != "0" or int(best["nights"]) != n:
            raise ValueError(f"{candidate} Pan-STARRS ranking changed")
        nights = [r for r in records("ps1/nights.csv") if r["candidate"] == candidate and int(r["used"])]
        mean = sum(float(r["central_score"]) for r in nights) / len(nights)
        if len(nights) != n or abs(mean - float(best["score"])) > 1e-5:
            raise ValueError(f"{candidate} nightly scores disagree with the reported mean")
    print("Verified the DECam outcomes and Pan-STARRS rankings")


def check_studies():
    subprocess.run([sys.executable, "-I", ROOT / "research/robotics/verify.py"], check=True)
    subprocess.run([sys.executable, "-I", ROOT / "research/bioacoustics/verify.py"], check=True)
    for study in ("astronomy", "astronomy/c023", "coastal", "lunar", "manufacturing", "mathematics",
                  "mathematics/divisors", "mathematics/advance"):
        print(f"Checking {study}", flush=True)
        script = ROOT / "research" / study / "run.py"
        subprocess.run([sys.executable, "-I", script, "--check"], check=True)

    math_check = ROOT / "research/mathematics/extension/run.py"
    subprocess.run([sys.executable, "-I", math_check, "--check", "--bounds-only"], check=True)
    period = ROOT / "research/mathematics/period/run.py"
    subprocess.run([sys.executable, "-I", period, "--check", "--bounds-only"], check=True)
    dual = ROOT / "research/mathematics/dual/check.py"
    subprocess.run([sys.executable, "-B", dual], check=True)
    batch = ROOT / "research/mathematics/batch/check.py"
    subprocess.run([sys.executable, "-B", batch, "--check"], check=True)
    for study in ("astronomy/variables", "mathematics/records"):
        subprocess.run([sys.executable, "-I", ROOT / "research" / study / "check.py"], check=True)
    lines = ROOT / "research/mathematics/lines/check.py"
    subprocess.run([sys.executable, "-I", lines, "--late"], check=True)
    for study in ("eclipse", "eclipse/catalog", "eclipse/geometry"):
        subprocess.run([sys.executable, "-I", ROOT / "research/lunar" / study / "check.py"], check=True)
    eclipse = ROOT / "research/lunar/eclipse"
    for script in ("verify_days.py", "verify_dawn.py", "check_skyline.py",
                   "verify_agreement.py", "audit_agreement.py", "verify_transit.py",
                   "verify_clip_match.py", "verify_offsets.py"):
        subprocess.run([sys.executable, "-I", eclipse / script], check=True)
    subprocess.run([sys.executable, "-BS", eclipse / "verify_shortlist.py"], check=True)
    for script in ("review_days.py", "compare_dawn.py", "breakdown.py", "local_shadow.py",
                   "transit.py", "dropouts.py"):
        subprocess.run([sys.executable, "-BS", eclipse / script, "--check"], check=True)
    independent = eclipse / "independent"
    for script in ("shield.py", "optical.py"):
        subprocess.run([sys.executable, "-BS", independent / script, "--check"], check=True)
    subprocess.run([sys.executable, "-I", independent / "verify_optical.py"], check=True)
    subprocess.run([sys.executable, "-I", ROOT / "research/mathematics/quantum/check.py"], check=True)
    subprocess.run([sys.executable, "-I", independent / "controls/check.py"], check=True)
    subprocess.run([sys.executable, "-I", independent / "verify_forecast.py"], check=True)
    lunar = ROOT / "research/lunar/replication"
    for script in ("check.py", "specificity/check.py", "flanks/check.py", "transfer/check.py",
                   "transfer/neighbors/verify.py", "families/check.py", "five/check.py",
                   "five/short/check.py", "five/physical/check.py", "five/gap/check.py",
                   "five/gap/check_display.py", "five/calendar/check.py",
                   "five/calendar/duration.py"):
        args = ["--check"] if script == "five/calendar/duration.py" else []
        subprocess.run([sys.executable, "-I", lunar / script, *args], check=True)


if __name__ == "__main__":
    check_links()
    check_diagrams()
    check_trials()
    check_orbit_tests()
    check_studies()
