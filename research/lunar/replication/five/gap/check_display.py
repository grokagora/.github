"""Check the A6 waveform player against the score tables without loading the tapes."""

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def scores(name):
    with (HERE / f"{name}.csv").open() as source:
        return [r for r in csv.DictReader(source)
                if (r["day"], r["anchor_s"], r["family"]) == ("1974-250", "63342.250", "A6")]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check():
    data = json.loads((HERE / "waveforms.json").read_text())
    require(data["anchor_utc"] == "1974-09-07T17:35:42.250Z" and data["window_s"] == [120, 600], "Epoch")
    vertical, = scores("vertical")
    expected = {"S12": ("MHZ", 8, 0, float(vertical["s12"]))}
    for r in scores("short"):
        expected["S"+r["station"]] = ("SHZ", 16, float(r["lag_s"]), float(r["correlation"]))
    sites = ["S12", "S14", "S15", "S16"]
    require([r["station"] for r in data["stations"]] == sites == sorted(expected), "Sites")
    for r in data["stations"]:
        site = r["station"]
        fields = r["channel"], r["rate_hz"], r["lag_s"], r["correlation"]
        require(fields == expected[site], f"{site} score or timing")
        n = r["rate_hz"] * 480
        x, y = r["candidate"], r["template"]
        for z in (x, y):
            require(len(z) == n, f"{site} sample count")
            require(abs(sum(z)/n) < 1e-5 and abs(sum(v*v for v in z)/n - 1) < 1e-5, f"{site} scaling")
        score = sum(a*b for a, b in zip(x, y))/n
        require(abs(score - r["correlation"]) < 1e-6, f"{site} displayed correlation")


if __name__ == "__main__":
    check()
