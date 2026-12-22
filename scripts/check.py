"""Validate references and replay the research tables offline."""

import csv
import json
import math
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from hashlib import sha256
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


def check_diagrams(workflow, calibration):
    source = ROOT / "scripts/diagrams"
    manifest = json.loads((source / "sources.json").read_text())
    layouts = ("bot-teams", "research-workflow")
    images = [stem + size + ".webp" for stem in layouts for size in ("", "-mobile")]
    files = ["workflow.css", "effect.js", *(name + ".html" for name in layouts)]
    for directory, names, key in [(source, files, "templates"), (ROOT / "assets", images, "exports")]:
        checksums = {name: sha256((directory / name).read_bytes()).hexdigest() for name in names}
        if checksums != manifest[key]:
            raise ValueError(f"Refresh the GitHub diagrams after changing {key}")

    inputs = {"brand.css", "brand/distortion.js", "logo.svg", "vendor/dm-sans.woff2", "vendor/mono.woff2",
              "vendor/newsreader.woff2", "vendor/newsreader-italic.woff2", "assets/paper.webp",
              "assets/calibration.webp", "assets/compact/calibration.webp", "assets/cubes/diagram.webp",
              "assets/stills/lift.webp", "assets/stills/lift-wide.webp"}
    if set(manifest["website"]) != inputs:
        raise ValueError("Check the brand assets and fonts in the diagram export")

    roles = ["Operations", "Scout", "Researcher", "Tester", "Reviewer", "Writer"]
    if workflow["roles"] != roles or workflow["status"] != "Planned workflow":
        raise ValueError("Check the planned Grok Bot roles and status")
    team, example = (ET.parse(source / f"{stem}.html").getroot() for stem in layouts)
    for template, expected in ((team, roles), (example, roles[1:])):
        canvas, = template.findall(".//canvas")
        if (canvas not in template.findall(".//div[@class='scene']/canvas")
                or canvas.get("class") != "digital-effect" or canvas.get("data-intensity") != "60"):
            raise ValueError("Keep the 60% glitch effect on the illustration only")
        names = [e.text for e in template.findall("ol/li/h2")]
        if names != expected or template.find("header/img").get("src") != "/logo.svg":
            raise ValueError("Check Grokagora branding and role order")
    if team.findtext("header/span") != workflow["status"] or "Codex" not in "".join(team.itertext()):
        raise ValueError("The workflow must show its planned status and supervisor")
    if [label.text for label in team.findall("footer/span")] != ["Private report", "Owner approval", "Public release"]:
        raise ValueError("Check the release decision")
    if "".join(example.find(".//h1").itertext()) != workflow["question"]:
        raise ValueError("The calibration heading differs from the study")
    for group, scores in zip(("raw-trials", "calibrated-trials"), zip(*calibration), strict=True):
        cells = [cell.text for cell in example.findall(f".//tr[@id='{group}']/td")]
        marks = ["✓" if clean else "×" for clean in scores]
        if cells != marks + [f"{sum(scores)}/{len(scores)}"]:
            raise ValueError(f"The {group} diagram disagrees with the trial records")

    for name in ("README.md", "profile/README.md"):
        content = (ROOT / name).read_text()
        prefix = RAW if name.startswith("profile/") else ""
        for stem in layouts:
            image = re.escape(f"{prefix}assets/{stem}")
            pattern = (rf'<picture>\s*<source media="\(max-width: 640px\)" srcset="{image}-mobile\.webp">'
                       rf'\s*<img src="{image}\.webp" alt="[^"]+">\s*</picture>')
            if not re.search(pattern, content):
                raise ValueError(f"Check the responsive {stem} artwork and alt text in {name}")


def check_workflow(calibration, contacts):
    workflow = json.loads((ROOT / "research/workflow.json").read_text(encoding="utf-8"))
    check_diagrams(workflow, calibration)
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
        for key in ("status", "question", "source", "trials", "report"):
            if workflow[key] not in page:
                raise ValueError(f"{name} omits the workflow {key}")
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
    subprocess.run([sys.executable, "-I", ROOT / "research/robotics/friction/verify.py"], check=True)
    subprocess.run([sys.executable, "-I", ROOT / "research/robotics/four-seconds/check.py"], check=True)
    subprocess.run([sys.executable, "-I", ROOT / "research/robotics/grip-agreement/check.py"], check=True)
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
    for study in ("astronomy/variables", "astronomy/kepler136", "mathematics/records"):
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
    subprocess.run([sys.executable, "-I", independent / "controls/night_check.py"], check=True)
    subprocess.run([sys.executable, "-I", independent / "controls/waves_check.py"], check=True)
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
