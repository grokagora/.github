# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Measure the moving shadows and drill stem in Apollo 15 EVA-3 TV images."""

import argparse
import csv
import hashlib
import io
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CLIPS = {
    "a15v.1640943.mpg": "f0780708c0405f384b87490d067b8c5e4cb4a0dee7aec2e7221cb00e7ac35bb1",
    "a15v.1641251.mpg": "d92411a9a624a18d2af2ed000225fe434363679706cdabf21384fbc0174a7905",
    "a15v.1641519.mpg": "d0cbae3e427ba0436584d483c0aeca7074e2f62ae90e8367663516d0540cc328",
    "a15v.1641702.mpg": "d9239c4e9d05de6e6ec20f2c2e27d86561a26010fe04a70287bf0cae86104ce3",
    "a15v_1641723.mov": "2cd5b68903825413d9fbb63d4b145373a2488e16b6caf7a253bc35f9a43acbf1",
}


def video(cache, name, sheets):
    path = cache / name
    if not path.exists():
        url = "https://apollojournals.org/alsj/a15/" + name
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", path, url], check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != CLIPS[name]:
        raise ValueError(f"Check movie version for {name}")
    if sheets:
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                path,
                "-an",
                "-vf",
                "fps=1/2,scale=180:-1,tile=8x13",
                "-frames:v",
                "1",
                "-y",
                path.with_suffix(".jpg"),
            ],
            check=True,
        )
    return path


def frames(path, first, stop):
    filters = f"fps=10,trim=start={first}:end={stop},setpts=PTS-STARTPTS,format=gray"
    data = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", path, "-an", "-vf", filters, "-f", "rawvideo", "-"]
    )
    return np.frombuffer(data, np.uint8).reshape((stop - first) * 10, 240, 352).astype(float)


def match(ref, image, box, sx=6, sy=6):
    """Integer translation maximizing normalized cross-correlation."""
    x, y, w, h = box
    a = ref[y : y + h, x : x + w]
    a = a - a.mean()
    left = max(14, x - sx)
    top = max(0, y - sy)
    b = image[top : min(235, y + h + sy), left : min(336, x + w + sx)]

    def total(q):
        s = np.pad(q.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        return s[h:, w:] - s[h:, :-w] - s[:-h, w:] + s[:-h, :-w]

    dots = np.einsum("ijmn,mn->ij", np.lib.stride_tricks.sliding_window_view(b, a.shape), a)
    scores = dots / np.sqrt((a * a).sum() * np.maximum(total(b * b) - total(b) ** 2 / a.size, 1e-8))
    yy, xx = np.unravel_index(scores.argmax(), scores.shape)
    return xx + left - x, yy + top - y, round(float(scores[yy, xx]), 3)


def shadow(path, first, ref_s, box, patches):
    images = frames(path, first, first + 4)
    for i, im in enumerate(images):
        dx, dy, score = match(images[(ref_s - first) * 10], im, box, 66, 8)
        row = [path.stem.split(".")[-1], first + i / 10, dx, dy, score]
        for x, y, w, h in patches:
            region = im[y + dy : y + dy + h, x + dx : x + dx + w]
            if score < 0.7 or region.shape != (h, w):
                row.extend(["", ""])
            else:
                row.extend([float(np.median(region)), round(float((region < 55).mean()), 3)])
        yield row


def line(im, low, high, offset):
    y = np.arange(82 + offset, 164 + offset)
    x = np.arange(low, high)[:, None, None]
    slope = np.arange(-8, 24)[None, :, None]
    col = np.rint(x + (y - 123) * slope / 40).astype(int)
    # A boundary between light and dark should fail the two-sided test.
    contrast = np.minimum(im[y, col - 5], im[y, col + 5]) - im[y, col]
    score = np.median(contrast, axis=-1)
    i, j = np.unravel_index(score.argmax(), score.shape)
    return low + i, j - 8, score[i, j], round(float((contrast[i, j] > 6).mean()), 3)


def stem(path):
    for first, stop, ref_i, ground, fender, low, high in [
        (28, 39, 68, (236, 124, 56, 62), (300, 138, 33, 57), 206, 247),
        (50, 55, 20, (15, 121, 22, 61), (206, 140, 64, 61), 90, 166),
    ]:
        images = frames(path, first, stop)
        ref = images[ref_i]
        for i, im in enumerate(images):
            land = match(ref, im, ground)
            wheel = match(ref, im, fender)
            pack = match(ref, im, (82, 64, 55, 61), 16, 18) if first == 28 else ("", "", "")
            collar = match(ref, im, (207, 101, 28, 57), 12, 18) if first == 28 else ("", "", "")
            fit = line(im, low, high, 0)
            bounds = [line(im, low, high, offset)[0] for offset in (-2, 2)]
            yield [first + i / 10, *land, *wheel, *pack, *collar, *fit, *bounds]


def table(name, header, rows, check):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    path = HERE / name
    if not check:
        path.write_text(buf.getvalue())
    elif path.read_text() != buf.getvalue():
        raise ValueError(f"Changed table {name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--sheets", action="store_true", help="Save 2-second contact sheets in cache")
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    for name in CLIPS:
        if args.sheets or name not in ("a15v.1640943.mpg", "a15v_1641723.mov"):
            video(args.cache, name, args.sheets)
    passes = [
        *shadow(
            args.cache / "a15v.1641251.mpg",
            97,
            98,
            (32, 18, 170, 113),
            [(50, 104, 75, 31), (140, 170, 37, 35), (197, 170, 37, 35)],
        ),
        *shadow(
            args.cache / "a15v.1641519.mpg",
            86,
            88,
            (26, 154, 104, 68),
            [(58, 172, 78, 32), (95, 55, 40, 40), (155, 55, 40, 40)],
        ),
    ]
    table(
        "silhouettes.csv",
        "clip video_s dx dy ncc ref ref_dark left left_dark right right_dark",
        passes,
        args.check,
    )
    table(
        "stem.csv",
        "video_s land_dx land_dy land_r wheel_dx wheel_dy wheel_r pack_dx pack_dy pack_r collar_dx collar_dy collar_r x slope40 contrast support x_up x_down",
        stem(args.cache / "a15v.1641702.mpg"),
        args.check,
    )


if __name__ == "__main__":
    main()
