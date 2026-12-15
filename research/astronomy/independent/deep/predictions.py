"""Generate C024 sky predictions from CFHT header metadata before photometry."""

import csv
import io
import re
import sys
from pathlib import Path

import numpy as np
from astropy.time import Time
from orbit import Track

ROOT = Path(__file__).resolve().parent
RAW = ROOT / ".raw"
NIGHTS = (range(1729722, 1729728), range(1891049, 1891058))
REFS = range(2452524, 2452527)


def headers(frame):
    text = (RAW / f"{frame}.hdr").read_text()
    for block in re.split(r"^END *\n", text, flags=re.M)[:-1]:
        fields = re.finditer(r"^([\w-]+)\s*=\s*([^/\n]+)", block, flags=re.M)
        yield {m[1]: m[2].strip().strip("'").strip() for m in fields}


def project(h, ra, dec):
    lon, lat = np.radians([ra - float(h["CRVAL1"]), dec])
    a = np.radians(float(h["CRVAL2"]))
    p = np.sin(lat) * np.sin(a) + np.cos(lat) * np.cos(a) * np.cos(lon)
    plane = np.degrees([np.cos(lat) * np.sin(lon),
                        np.sin(lat) * np.cos(a) - np.cos(lat) * np.sin(a) * np.cos(lon)]) / p
    matrix = [[float(h[f"CD{i}_{j}"]) for j in (1, 2)] for i in (1, 2)]
    return np.linalg.solve(matrix, plane) + [float(h["CRPIX1"]), float(h["CRPIX2"])]


def detector(frame, ra, dec):
    candidates = []
    for ext, h in enumerate(headers(frame)):
        if ext == 0:
            continue
        x, y = project(h, ra, dec)
        left, right, bottom, top = map(int, re.findall(r"\d+", h["DATASEC"]))
        margin = min(x - left, right - x, y - bottom, top - y)
        candidates.append((margin, ext, h["EXTNAME"], x, y))
    return max(candidates)


def mid(frame):
    primary = next(headers(frame))
    return float(primary["MJD-OBS"]) + float(primary["EXPTIME"]) / 172800


def predict():
    track = Track("C024")
    frames = [n for night in NIGHTS for n in night]
    dates = [mid(n) for n in frames]
    assert not track.nights.intersection(map(int, dates))
    sky = track.predict(dates, errors=True)
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(["role", "field", "frame", "band", "mjd_mid_utc", "ra_deg", "dec_deg",
                    "minor_as", "major_as", "radius_as", "ext", "ccd", "x", "y", "edge_px"])
    for night, radius in zip(NIGHTS, [2.0, 0.9]):
        for n in [*night, *REFS]:
            ref = n in REFS
            ra, dec, lo, hi = sky[frames.index(night[0] if ref else n)]
            edge, ext, ccd, x, y = detector(n, ra, dec)
            role = "static" if ref else "test" if edge >= 25 else "exclude"
            table.writerow([role, str(Time(mid(night[0]), format="mjd").isot)[:10], n,
                            next(headers(n))["FILTER"], f"{mid(n):.9f}", f"{ra:.9f}",
                            f"{dec:.9f}", f"{lo:.4f}", f"{hi:.4f}", radius, ext, ccd,
                            f"{x:.2f}", f"{y:.2f}", f"{edge:.2f}"])
    return out.getvalue()


if __name__ == "__main__":
    table = predict()
    if "--check" in sys.argv:
        if table != (ROOT / "predictions.csv").read_text():
            raise SystemExit("Predictions changed")
    else:
        sys.stdout.write(table)
