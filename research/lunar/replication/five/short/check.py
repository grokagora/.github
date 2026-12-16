"""Recompute the short-period decisions, counts and displayed trace correlations offline."""

import csv
import hashlib
import json
import math
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
LOCKS = {
    "protocol.md": "dea6d5cdbcdfa82320c0ca780e4e77bd6f43a4e85935af637fde6b04b39b5e01",
    "search.md": "4a8e5faae2045e3ae18a6a5bdb785d507ec49184923680258eb14fc1f7b2db5c",
    "long.md": "f3b85cae3cc504574644f36dfed7e58e374b15b204e8f3bcf247eb118c3a334d",
    "peaks.csv": "4e10bba4294c31638fbc052937c364b4d908b5a4e1ea6985682d67b268ed7f7e",
    "matches.csv": "f4cfa778c48e6ecb010f4d24cc600cdc7b00776efd6625ea728670400bcada6e",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(name):
    with (HERE / f"{name}.csv").open() as f:
        return list(csv.DictReader(f))


def passed(r, threshold):
    n, higher = int(r["shifts"]), int(r["at_least_as_high"])
    score = float(r.get("mean", r.get("correlation")))
    tail = (higher+1)/(n+1)
    require(0 <= higher <= n and abs(tail-float(r["tail"])) <= 5.01e-9, "Shift counts")
    require(abs(float(r["lag_s"])) <= .25, "Lag outside allowed range")
    return n >= 10000 and score > 0 and tail <= threshold


def initial():
    matches = table("matches")
    require(len(matches) == 27, "Expected 9 times and 3 sensors")
    for site in ("14", "15", "16"):
        group = [r for r in matches if r["station"] == site]
        counts = {"known": 0, "training": 0, "candidate": 0}
        for r in group:
            case = r["kind"]
            ok = r["shifts"] != "" and passed(r, .05/6 if case == "candidate" else .01)
            require(int(r["rank_pass"]) == ok, "Initial rank decision")
            counts[case] += ok
            if case == "candidate":
                require(r["supported"] == "1" and int(r["at_least_as_high"]) == 0, "Candidate ranks")
        require(counts == {"training": 3, "known": 1 if site == "14" else 4, "candidate": 2},
                "Site summary")
    print("All 6 candidates by site and all 18 available control tests passed")


def follow_up():
    hours = sum(int(r["shifts"]) for r in table("coverage"))/16/3600
    require(len(table("coverage")) == 18 and round(hours, 3) == 199.829, "Exposure")
    require(sum(passed(r, .01) for r in table("training")) == 27, "Leave-one-out")
    peaks = table("peaks")
    require(len(peaks) == 2, "Peak count")
    source = HERE.parents[2] / "events.csv"
    with source.open() as f:
        starts = [datetime.strptime(r["event"], "%Y-%j-%H%M") for r in csv.DictReader(f)]
    for p in peaks:
        a, b = float(p["z15"]), float(p["z16"])
        require(a*b>0 and min(abs(a), abs(b)) >= 4 and abs(a+b)/math.sqrt(2) >= 8, "Search gate")
        require(abs(abs(a+b)/math.sqrt(2)-float(p["score"])) < .00002, "Combined score")
        time = datetime.strptime(p["date"], "%Y-%j") + timedelta(seconds=float(p["anchor_s"]))
        nearest = min(starts, key=lambda x: abs(time-x))
        diff = (time-nearest).total_seconds()
        require(abs(diff) == abs(float(p["offset_s"])) and nearest.strftime("%Y-%j-%H%M") == p["nearest"],
                "Nearest start")
        if p["group"] == "outside":
            require(time.isoformat(timespec="milliseconds")+"Z" == "1977-04-28T21:04:16.750Z"
                    and diff == 5536.75 and p["family"] == "A74", "A74 alignment")
        else:
            require(abs(diff) <= 180 and p["label"] == p["family"] == "A6", "Known comparison")
    sites = table("sites")
    long = table("long")
    require(len(sites) == 4 and len(long) == 16, "Follow-up count")
    for r in sites + long:
        require(passed(r, .05/16) and r["passes"] == "1", "Missed follow-up")
    for r in long:
        scores = [float(r[c]) for c in ("mh1", "mh2", "mhz") if r[c]]
        require(min(scores) > 0 and abs(sum(scores)/len(scores)-float(r["mean"])) < 1.1e-8, "Long components")
    print(f"{hours:.3f} hours, two peaks, both pass the 14 and 17 tests and all 8 long-period tests")


def diagnostics():
    rows = [r for r in table("rivals") if r["mean"]]
    own = [r for r in rows if r["source"] == "A74"]
    other = [r for r in rows if r["source"] != "A74"]
    require(len(own) == 6 and len(other) == 160 and len({r["source"] for r in other}) == 62,
            "Reference counts")
    require(min(float(r["mean"]) for r in own) > max(float(r["mean"]) for r in other), "Rival beats A74")
    for r in table("thermal"):
        require(r["matched_seconds"] == "480" and int(r["rails"]) == float(r["gap_seconds"]) == 0,
                "Short gap or clipping")
        require(not 115 <= float(r["peak_mid_s"]) <= 605, "Overlapping peak")
    for r in table("telemetry"):
        require(int(r["copies"]) == int(r["synthetic"]) == 0, "Copied samples or synthetic timing")
        if r["date"] == "1977-118":
            require(float(r["max_step_s"]) <= .606 and int(r["lp_rails"]) == 0, "April hardware")
    for r in table("artifacts"):
        limit = float(r["off_site_max_abs"])
        require(min(float(r[k]) for k in ("frame_removed", "lp_residual", "first_half", "second_half")) > limit,
                "Sensitivity check")
    print("A74 leads all 160 alternatives. Thermal timing and telemetry checks passed")


def samples():
    data = json.loads((HERE / "waveforms.json").read_text())
    require(data["anchor_utc"] == "1977-04-28T21:04:16.750Z" and data["window_s"] == [120, 600], "Epoch")
    require([r["station"] for r in data["stations"]] == ["S12", "S14", "S15", "S16", "S17"], "Sites")
    for r in data["stations"]:
        x, y = r["candidate"], r["template"]
        require(r["rate_hz"] == 16 and len(x) == len(y) == 7680, "Short waveform")
        for z in (x, y):
            require(abs(sum(z)/len(z)) < 1e-5 and abs(sum(v*v for v in z)/len(z)-1) < 1e-5, "Scaling")
        require(abs(sum(a*b for a, b in zip(x,y))/len(x) - r["correlation"]) < 1e-5, "Displayed correlation")


if __name__ == "__main__":
    for name, digest in LOCKS.items():
        require(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, f"Changed input {name}")
    initial()
    follow_up()
    diagnostics()
    samples()
