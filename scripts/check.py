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


def check_studies():
    for study in ("astronomy", "astronomy/c023", "coastal", "lunar", "manufacturing", "mathematics"):
        print(f"Checking {study}", flush=True)
        script = ROOT / "research" / study / "run.py"
        subprocess.run([sys.executable, "-I", script, "--check"], check=True)


if __name__ == "__main__":
    check_links()
    check_diagrams()
    check_trials()
    check_studies()
