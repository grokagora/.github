"""Measure the motion of 2010 WD81 in Pan-STARRS1 i-band warp cutouts."""

import argparse
import csv
import io
import math
import struct
import subprocess
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
CENTER = "ra=74.372775&dec=38.88736111"
SERVICE = "https://ps1images.stsci.edu/cgi-bin/"
INDEX = SERVICE + "ps1filenames.py?" + CENTER + "&filters=i&type=warp"
WINDOW = range(40, 61)
WCS = {
    "BITPIX": -32, "NAXIS": 2, "NAXIS1": 100, "NAXIS2": 100,
    "CRVAL1": 75, "CRVAL2": 38, "CRPIX1": -6980.5, "CRPIX2": -12752,
    "CDELT1": 6.94444461259994e-5, "CDELT2": 6.94444461259994e-5,
    "PC001001": -1, "PC001002": 0, "PC002001": 0, "PC002002": 1,
}
# Seconds of RA and declination in 04h57m and +38°53′, respectively, from MPEC 2026-X162.
MPC = {
    "56994_39566": (29.518, 14.67),
    "56994_40719": (29.466, 14.50),
    "56994_43042": (29.374, 14.48),
}


def fetch(url):
    return subprocess.check_output(["curl", "-fsS", "--max-time", "30", "--retry", "2", url])


def pixels(data):
    header = {}
    for offset in range(0, len(data), 80):
        card = data[offset:offset + 80].decode("ascii")
        if card[:8] == "END     ":
            break
        if card[8] == "=":
            header[card[:8].strip()] = card[10:].split("/")[0].strip(" '")
    else:
        raise ValueError("Missing FITS header end")
    if header["CTYPE1"] != "RA---TAN" or header["CTYPE2"] != "DEC--TAN":
        raise ValueError("Unrecognized projection")
    for key, value in WCS.items():
        if not math.isclose(float(header[key]), value):
            raise ValueError(f"Unexpected {key} in FITS cutout")
    start = ((offset + 80 + 2879) // 2880) * 2880
    return struct.unpack_from(">10000f", data, start)


def smooth(image):
    sky = [v for v in image if math.isfinite(v)]
    if not sky:
        return
    zero = median(sky)
    noise = 1.4826 * median(abs(v - zero) for v in sky)
    if noise == 0:
        return
    kernel = [(100 * y + x, math.exp(-(x * x + y * y) / (2 * 1.8**2)))
              for x in range(-5, 6) for y in range(-5, 6)]
    weight = sum(w for _, w in kernel)
    for y in WINDOW:
        for x in WINDOW:
            signal = coverage = 0.0
            for offset, w in kernel:
                v = image[100 * y + x + offset]
                if math.isfinite(v):
                    signal += w * (v - zero)
                    coverage += w
            if coverage >= 0.9 * weight:
                yield (x, y), signal / (coverage * noise)


def archive_maps():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["stamp", "y", *WINDOW])
    for line in sorted(fetch(INDEX).decode().splitlines()[1:]):
        filename = line.split()[7]
        stamp = filename.split(".")[-2]
        url = SERVICE + "fitscut.cgi?" + CENTER + "&size=100&format=fits&red=" + filename
        scores = dict(smooth(pixels(fetch(url))))
        for y in WINDOW:
            row = [f"{scores[x, y]:.4f}" if (x, y) in scores else "" for x in WINDOW]
            writer.writerow([stamp, y, *row])
    return out.getvalue()


def projected(ra_sec, dec_sec):
    da = math.radians(15 * (4 + 57 / 60 + ra_sec / 3600) - WCS["CRVAL1"])
    d = math.radians(38 + 53 / 60 + dec_sec / 3600)
    d0 = math.radians(WCS["CRVAL2"])
    u = math.cos(d) * math.cos(da)
    denom = math.sin(d) * math.sin(d0) + u * math.cos(d0)
    east = math.cos(d) * math.sin(da) / denom
    north = (math.sin(d) * math.cos(d0) - u * math.sin(d0)) / denom
    return (WCS["CRPIX1"] - 1 - math.degrees(east) / WCS["CDELT1"],
            WCS["CRPIX2"] - 1 + math.degrees(north) / WCS["CDELT2"])


def load(maps):
    frames = {}
    reader = csv.reader(io.StringIO(maps))
    if next(reader) != ["stamp", "y", *map(str, WINDOW)]:
        raise ValueError("Unexpected map columns")
    for stamp, y, *row in reader:
        scores = frames.setdefault(stamp, {})
        for x, v in zip(WINDOW, row, strict=True):
            if v:
                scores[x, int(y)] = float(v)
    return frames


def peak(scores):
    x, y = max(scores, key=scores.get)
    top = scores[x, y]

    def offset(dx, dy):
        left = scores.get((x - dx, y - dy))
        right = scores.get((x + dx, y + dy))
        if left is None or right is None or left == right == top:
            return 0
        return (right - left) / (2 * (2 * top - left - right))

    return x + offset(1, 0), y + offset(0, 1)


def measure(frames):
    scale = WCS["CDELT2"] * 3600
    results = io.StringIO()
    writer = csv.writer(results, lineterminator="\n")
    writer.writerow(["stamp", "role", "valid_pixels", "peak_score", "peak_x", "peak_y",
                     "mpc_x", "mpc_y", "offset_arcsec"])
    positions = {}
    reference = {stamp: projected(*coords) for stamp, coords in MPC.items()}
    for stamp, scores in frames.items():
        role = "control" if stamp < "56994" else "additional"
        if not scores:
            writer.writerow([stamp, role, 0, *[""] * 6])
            continue
        positions[stamp] = peak(scores)
        fields = [f"{v:.3f}" for v in positions[stamp]]
        if stamp in reference:
            role = "published"
            fields.extend(f"{v:.3f}" for v in reference[stamp])
            fields.append(f"{scale * math.dist(positions[stamp], reference[stamp]):.3f}")
        else:
            fields.extend([""] * 3)
        writer.writerow([stamp, role, len(scores), f"{max(scores.values()):.4f}", *fields])

    first, last = min(MPC), max(MPC)
    elapsed = (int(last[-5:]) - int(first[-5:])) * 1440 / 100000
    for name, points in [("Measured", positions), ("Published", reference)]:
        distance = math.dist(points[first], points[last]) * scale
        print(f"{name} displacement {distance:.3f} arcsec over {elapsed:.2f} min")
    controls = [max(v.values()) for k, v in frames.items() if k < "56994" and v]
    print(f"{len(controls)} usable controls, highest peak {max(controls):.4f}")
    print(f"Lowest published-frame peak {min(max(frames[k].values()) for k in MPC):.4f}")
    return results.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true", help="retrieve and reduce PS1 cutouts")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="verify the saved tables (default)")
    mode.add_argument("--write", action="store_true", help="replace local CSVs with new results")
    args = parser.parse_args()
    maps = HERE / "maps.csv"
    results = HERE / "measurements.csv"
    data = archive_maps() if args.archive else maps.read_text()
    report = measure(load(data))
    if args.write:
        if args.archive:
            maps.write_text(data, newline="")
        results.write_text(report, newline="")
        return
    if args.archive and data != maps.read_text():
        raise SystemExit("Archive scores differ from maps.csv")
    if report != results.read_text():
        raise SystemExit("Computed peaks differ from measurements.csv")
    print("Measurements match the saved table.")


if __name__ == "__main__":
    main()
