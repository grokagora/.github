"""Validate references and replay the research tables offline."""

import csv
import json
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


def read_diagram(path):
    source = path.read_text(encoding="utf-8")
    if "<!" in source or "<?" in source:
        raise ValueError(f"{path.name} must be a standalone SVG")
    svg = ET.fromstring(source)
    if svg.get("role") != "img" or svg.get("aria-labelledby") != "title description":
        raise ValueError(f"{path.name} needs an accessible name and description")
    for tag, key in (("title", "title"), ("desc", "description")):
        if not svg.findtext(f"{{*}}{tag}[@id='{key}']", "").strip():
            raise ValueError(f"{path.name} needs a {tag}")

    ids = [e.get("id") for e in svg.iter() if "id" in e.attrib]
    references = {f"#{key}" for key in ids}
    if len(references) != len(ids):
        raise ValueError(f"Duplicate ID in {path.name}")
    for element in svg.iter():
        tag = element.tag.removeprefix("{http://www.w3.org/2000/svg}")
        if tag not in {"svg", "title", "desc", "defs", "g", "path", "circle", "rect", "use", "text", "tspan"}:
            raise ValueError(f"Unexpected {tag} in {path.name}")
        if tag == "use" and element.get("href") not in references:
            raise ValueError(f"Unknown reference in {path.name}")
        for name, value in element.attrib.items():
            if name == "href" and tag == "use":
                continue
            if (name.lower().startswith(("{", "on")) or name in {"href", "style"}
                    or re.search(r"url\s*\(", value, re.I)):
                raise ValueError(f"Unexpected {name} in {path.name}")
    return svg


def check_diagrams(workflow):
    diagrams = {path.name: read_diagram(path) for path in (ROOT / "assets").glob("*.svg")}
    roles = ["Operations", "Scout", "Researcher", "Tester", "Reviewer", "Writer"]
    if workflow["roles"] != roles or workflow["status"] != "Planned workflow":
        raise ValueError("Check the planned Grok Bot roles and status")
    labels = {
        "status": workflow["status"],
        "private": "Private report",
        "approval": "Owner approval",
        "public": "Public release",
    }
    for layout in ("bot-teams.svg", "bot-teams-mobile.svg"):
        diagram = diagrams[layout]
        names = [e.text for e in diagram.findall(".//{*}text[@class='role']")]
        if names != roles:
            raise ValueError(f"{layout} differs from the planned role order")
        for key, label in labels.items():
            if diagram.findtext(f".//{{*}}text[@id='{key}']") != label:
                raise ValueError(f"{layout} must show {label}")
        description = diagram.findtext("{*}desc")
        for label in [*roles, "Codex", "private report", "owner approval"]:
            if label not in description:
                raise ValueError(f"{layout} description omits {label}")
    for layout in ("research-workflow.svg", "research-workflow-mobile.svg"):
        names = {e.text for e in diagrams[layout].findall(".//{*}text")}
        if not set(roles[1:]) <= names or "Operations" in names:
            raise ValueError(f"{layout} should show the five original roles")


def check_workflow(calibration, contacts):
    workflow = json.loads((ROOT / "research/workflow.json").read_text(encoding="utf-8"))
    check_diagrams(workflow)
    if workflow["study"] != "twinwm" or workflow["source"] != "https://arxiv.org/abs/2612.08422":
        raise ValueError("Check the original calibration source")
    revision = workflow["evidenceRevision"]
    base = f"{REPO}/blob/{revision}/research"
    if (not re.fullmatch("[0-9a-f]{40}", revision)
            or workflow["trials"] != f"{base}/trials.csv"
            or workflow["report"] != f"{base}/README.md#clean-placements"):
        raise ValueError("Pin the study and trial links to the same evidence revision")

    total = len(calibration)
    if workflow["pairs"] != total:
        raise ValueError("Calibration pair count differs from the trials")
    for side, scores, count in zip(("raw", "calibrated"), zip(*calibration), contacts, strict=True):
        if workflow[side] != {"clean": sum(scores), "contacts": count}:
            raise ValueError(f"Check the {side} calibration measurements")

    for name in ("README.md", "profile/README.md"):
        content = (ROOT / name).read_text(encoding="utf-8")
        page = content.partition("## How Grok Bot teams will work")[2].partition("\n## ")[0]
        if re.findall(r"\d+/\d+", page) != [f"{sum(scores)}/{total}" for scores in zip(*calibration)]:
            raise ValueError(f"{name} differs from the original calibration scores")
        prefix = RAW if name.startswith("profile/") else ""
        for key in ("status", "question", "source", "trials", "report"):
            if workflow[key] not in page:
                raise ValueError(f"{name} omits the workflow {key}")
        if (f'media="(max-width: 640px)" srcset="{prefix}assets/bot-teams-mobile.svg"' not in page
                or not re.search(rf'<img src="{re.escape(prefix)}assets/bot-teams\.svg" alt="[^"]+"', page)):
            raise ValueError(f"Check the responsive Grok Bot diagram and alt text in {name}")
    print("Verified the planned team diagrams and calibration evidence links")


def check_trials():
    pairs = defaultdict(list)
    seeds = set()
    hits = contacts = 0
    calibration_contacts = [0, 0]
    with (ROOT / "research/trials.csv").open(newline="", encoding="utf-8") as source:
        for i, row in enumerate(csv.DictReader(source), start=2):
            name = row["comparison"]
            seed = int(row["seed"])
            if not name or seed in seeds or int(row["trial"]) != len(pairs[name]) + 1:
                raise ValueError(f"Invalid trial or duplicate seed on row {i}")
            seeds.add(seed)
            scores = []
            for index, side in enumerate(("baseline", "candidate")):
                error = float(row[f"{side}_final_error_cm"])
                contact = int(row[f"{side}_contact_sample"])
                if not math.isfinite(error) or error < 0 or contact not in (0, 1):
                    raise ValueError(f"Invalid {side} measurement on row {i}")
                clean = error < 5 and not contact
                if int(row[f"{side}_clean"]) != clean:
                    raise ValueError(f"Incorrect {side} score on row {i}")
                hits += error < 5
                contacts += contact
                if name == "Reference calibration":
                    calibration_contacts[index] += contact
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
    check_workflow(calibration, calibration_contacts)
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
    check_trials()
    check_orbit_tests()
    check_studies()
