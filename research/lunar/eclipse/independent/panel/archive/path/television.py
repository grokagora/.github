"""Reproduce the later TV sightline check. Run with Python 3 and ffmpeg on PATH.

The 352 x 240 recording is insufficient to identify cells. Pixel ranges summarize
the visible suit and empty sky only. No high-resolution detector claim follows.
"""

import subprocess
from hashlib import sha256
from math import atan2, cos, degrees, radians, sin, tan
from pathlib import Path
from statistics import median

URL = "https://apollojournals.org/alsj/a15/a15v.1475315.mpg"
HASH = "f78ffeae13dcf39cc80fed0d35b932c74484376145ff703435c5826831c58aea"
clip = Path(__file__).parent / ".raw" / "a15v.1475315.mpg"
clip.parent.mkdir(exist_ok=True)
if not clip.exists():
    subprocess.run(["curl", "-fsSL", "--max-time", "90", URL, "-o", str(clip)], check=True)
if sha256(clip.read_bytes()).hexdigest() != HASH:
    raise ValueError("Check MPG source version")

# ALSJ GET 147:54:24, :30, :36, matched to speech by ear and 8 kHz/50 ms RMS.
# ffmpeg -i .raw/a15v.1475315.mpg -ar 8000 -ac 1 -vn -f s16le tv.bin
# Ground confirmation has a tone at 70.20 and voice at ~70.5.
origins = [84 - 70.5, 90 - 76.80, 96 - 82.20]
print("Audio origins, seconds after 17:27:00 UTC:", [round(v, 2) for v in origins])
base = round(median(origins) * 2) / 2
print("Rounded median:", base)
# NASA SP-289 fig. 5-52. Reproduce point readings from camera dot and C/S via:
# pdftoppm -f 119 -l 119 -scale-to 9120 -x 1930 -y 1410 -W 1420 -H 804 -png -singlefile as15psr.pdf rover_zoom
bearing = degrees(atan2(1010 - 287, 115 - 491))
print(f"Map camera azimuth {bearing:.1f}°")
# Local Horizons Sun 17:28:00 to 17:29:00 UTC rounded to hundredths.
sun = 107.10
alt = 31.33
for b in (114, bearing, 118):
    right = sin(radians(b - sun))
    # Square roof projection. x limits estimated by eye. Corner alone is predicted,
    # subject to roll, alignment and dimensions of actual panel.
    a = radians(b - 90)
    northwest = 193 + (253 - 193) * cos(a) / (cos(a) + sin(a))
    print(
        f"Camera {b:.1f}°, NW corner x≈{northwest:.0f}, right {right:.3f} m, up {tan(radians(alt)):.3f} m per horizontal m"
    )
t0 = 89
raw = subprocess.check_output(
    [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(clip),
        "-ss",
        str(t0),
        "-t",
        "18",
        "-an",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "gray",
        "-",
    ]
)
frame = 352 * 240
for sec, channel in [(62.301, "AX6"), (88.262, "AX4"), (107.582, "AX5"), (116.638, "AX6")]:
    offset = sec - base
    print(f"{channel} at ~{offset:.2f}s")
    if offset < 90:
        continue
    samples = []
    for i in range(len(raw) // frame):
        t = t0 + i * 1001 / 30000
        if abs(t - offset) > 2:
            continue
        p = raw[i * frame : (i + 1) * frame]
        samples.append(
            [
                sum(v >= 100 for y in range(10, 90) for v in p[y * 352 + x : y * 352 + x + 31])
                for x in (130, 229)
            ]
        )
    print(
        f"{len(samples)} frames, 31x80 px comparison patches, left and right brightness counts [min,max]:",
        [(min(c), max(c)) for c in zip(*samples)],
    )
