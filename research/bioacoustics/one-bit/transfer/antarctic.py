"""Reconstruct the eleven Antarctic deployments from verified archives."""

import argparse
import csv
import hashlib
import io
import tarfile
import zlib
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import soundfile as sf
from scipy.fft import fft, ifft, irfft, rfft
from scipy.signal import butter, resample_poly, sosfilt
from scipy.signal.windows import tukey

HERE = Path(__file__).parent
TIE_SEED = 20261216
SIZE = 5591313490
BUDGETS = (5, 10, 20)
DIGESTS = [
    "825c7a2e188f2b4137df09f0670b22a34a838d5dc419cc7354d54d782555830d",
    "3cae115192fd0d335e9879ccd0d527a7893dade7fd8f4c68df916307d806325a",
]
ROOT = "2026_BioDCASE_development_set/train"
SITES = {
    "ballenyislands2015": 205,
    "elephantisland2013": 2247,
    "elephantisland2014": 2592,
}
CHUNKS = (
    (300, 39574, "52394a3a39496b32ae48ac66606271a7af349ac0dd233e096152255c6365b732"),
    (
        161701,
        905130,
        "734610e75e6b3bea150a232d9fe34099c1bc0b2450b937f697045513d781f079",
    ),
    (
        1025053,
        101688349,
        "a2a52a026e51696524127dddafebfbdf70be5c55f745315b00b3548309d11d37",
    ),
    (
        101688349,
        202351645,
        "a3832329cf6fc98ec0e07f24c18bc73e3c2a1efda092faa8116dd832a809811c",
    ),
    (
        202351645,
        303014941,
        "26de9eb12f983b243afd7da7bb2f7bee102f96ff9bc56ffd01ab54b7bcdadd8c",
    ),
    (
        303014941,
        403678237,
        "2f009973b69b1f83d317237b128ab254f5863f9b25daf50211d4dd7cc746e7ef",
    ),
    (
        403678237,
        504341533,
        "c1ff003236c62ab6df4112b927df22c1b4fff163adc4500a2e58c1a50232ee3a",
    ),
    (
        504341533,
        605004829,
        "42fd408835c23e63c9d0f924e8be35ced6a4b44da5c03e983883324f3c782375",
    ),
    (
        605004829,
        673496459,
        "73bcf5776f2b6003bc51c06560edeb9a6b7e62ac2b14f7583cf812cb1332cd2c",
    ),
    (
        1271328777,
        1371992073,
        "07fcbeef31924e0e5c3d400c2ef69fba24217b1f21d286b6122bc02e890b9d9b",
    ),
    (
        1371992073,
        1472655369,
        "c92e21eab606ebf0c007cff7fc1acb7b187ff0ed1437731e9ae241795cec0497",
    ),
    (
        1472655369,
        1573318665,
        "8875c0750b20196d43e9133cccacde51dcfdf581366392ea93a723ecbb74f890",
    ),
    (
        1573318665,
        1673981961,
        "afde6778b17a2f0d0bbfdf6cf212017ef0b55613ef50717d6b5d334b26bc953d",
    ),
    (
        1673981961,
        1774645257,
        "08cbac8063251f0b7e96a902b49a187250440b3afc4399c8fe39f3d845432758",
    ),
    (
        1774645257,
        1875308553,
        "27d30503bbe8e5b81f5eaaa4b82ab0113fde4fc505fdee09c7ff1bcd350e0526",
    ),
    (
        1875308553,
        1975971849,
        "4629d3859a3bb0974fed24c30d94bf7ed01080772c8c61241adfd2295a9c7b50",
    ),
    (
        1975971849,
        2051393665,
        "a40fc182d7ce7d7681a30869b13342c65d8f86bc76e876def82d131877608b2d",
    ),
    (
        5590270502,
        SIZE,
        "dee7f0cc8de0a1ff4b404ab965575585ed5f82c1cb26bebc04129f2bc9907036",
    ),
)
SETS = (
    {"casey2014": 194, "casey2017": 187, "greenwich2015": 190, "kerguelen2005": 200},
    {
        "kerguelen2014": 200,
        "kerguelen2015": 200,
        "maudrise2014": 200,
        "rosssea2014": 176,
    },
    SITES,
)
SWEEPS = ((30, 15, 225), (28, 16, 120), (24, 15, 90))
METHODS = ("down", "up", "single", "energy", "local", "flanks")
RATE = 100
WIDTH = 500
FFT = 750


def kernel(start, end, n):
    t = np.arange(n) / RATE
    phase = 2 * np.pi * (start * t + 0.5 * (end - start) * t * t * RATE / n)
    wave = tukey(n, alpha=0.5) * np.exp(1j * phase)
    wave /= np.linalg.norm(wave)
    return fft(wave[::-1].conj(), n=FFT), (n - 1) // 2


DOWN = [kernel(a, b, n) for a, b, n in SWEEPS]
UP = [kernel(b, a, n) for a, b, n in SWEEPS]


def peak(spec, bank):
    best = np.zeros(len(spec))
    for template, offset in bank:
        response = ifft(spec * template, axis=1)[:, offset : offset + WIDTH]
        best = np.maximum(best, np.max(np.abs(response), axis=1) ** 2)
    return best


def score(x):
    assert x.shape[1] == WIDTH and 0 < len(x) <= 60
    raw = x * tukey(WIDTH, alpha=0.06)
    spectrum = rfft(raw, axis=1)
    floor = max(np.median(np.abs(spectrum)) * 1e-6, 1e-20)
    white = spectrum / np.maximum(np.median(np.abs(spectrum), axis=0), floor)
    denom = 1 + np.mean(np.abs(white[:, 50:201]) ** 2, axis=1)
    spec = fft(irfft(white, axis=1), n=FFT, axis=1)
    down = peak(spec, DOWN) / denom
    up = peak(spec, UP) / denom
    single = peak(fft(raw, n=FFT, axis=1), DOWN[:1])
    windows = np.lib.stride_tricks.sliding_window_view(x, 100, axis=1)[:, ::20, :]
    power = np.abs(rfft(windows * np.hanning(100), axis=2)) ** 2
    energy = power[:, :, 15:31].sum(axis=2).max(axis=1)
    flank = np.maximum(power[:, :, 10:16].mean(axis=2), power[:, :, 35:41].mean(axis=2))
    ratio = power[:, :, 18:26].mean(axis=2) / np.maximum(flank, floor**2)
    return np.column_stack(
        (
            down,
            up,
            single / max(np.median(single), floor**2),
            energy,
            energy / max(np.median(energy), floor**2),
            ratio.max(axis=1),
        )
    )


def whiten(x):
    spectrum = rfft(x * tukey(WIDTH, alpha=0.06), axis=1)
    mag = np.abs(spectrum)
    floor = max(np.median(mag) * 1e-6, 1e-20)
    return spectrum / np.maximum(np.median(mag, axis=0), floor)


FILTER = butter(3, (15, 27), fs=100, btype="bandpass", output="sos")
WEIGHTS = (-1, 2, 2, -1, -2, -1, 1, 1, 0, -1)
NAMES = (*METHODS, "power", "delay", "filtered", "sign", "density", "welch")


def windows(v):
    total = np.cumsum(
        v, axis=1, dtype=np.int32 if v.dtype.kind in "biu" else np.float64
    )
    return total[:, 100:481:10] - total[:, 10:391:10]


def bit_scores(packed):
    bits = np.unpackbits(packed).reshape(-1, WIDTH)
    evidence = np.zeros((len(bits), 490), np.int8)
    for lag, weight in enumerate(WEIGHTS, 1):
        if weight:
            delta = bits[:, :490] ^ bits[:, lag : 490 + lag]
            evidence += weight * delta.view(np.int8)
    w = windows(evidence)
    return w.max(axis=1).astype(np.int64) * 100000 + w.sum(axis=1)


def relative_power(x):
    wave = np.lib.stride_tricks.sliding_window_view(x, 100, axis=1)[:, ::50, :]
    energy = abs(rfft(wave * np.hamming(100), axis=2)) ** 2
    welch = energy[:, :-2, :] + energy[:, 1:-1, :] + energy[:, 2:, :]
    target = welch[:, :, 15:27].mean(axis=2)
    side = np.concatenate((welch[:, :, 10:16], welch[:, :, 30:41]), axis=2).mean(axis=2)
    return (target / np.maximum(side, 1e-40)).max(axis=1)


def encode(x):
    y = sosfilt(FILTER, x, axis=1)
    scale = max(abs(y[:, 10:]).mean(), 1e-20)
    return y > 2.5 * scale, y / scale


def controls(x, bits, y):
    spectrum = abs(whiten(x)) ** 2
    power = spectrum[:, 75:151].mean(axis=1) / (1 + spectrum[:, 50:201].mean(axis=1))
    v = np.zeros((len(y), 490))
    for lag, weight in enumerate(WEIGHTS, 1):
        if weight:
            v += weight * (y[:, :490] - y[:, lag : lag + 490]) ** 2
    delay = windows(v).max(axis=1)
    filtered = windows(y**2).max(axis=1)
    signs = np.packbits(y > 0)
    # Pad the final half-byte only for the sign control on odd-sized blocks.
    if len(y) % 2:
        signs = np.packbits(np.vstack([y > 0, np.zeros(WIDTH, bool)]))
    sign = bit_scores(signs)[: len(y)]
    duty = windows(bits)
    density = duty.max(axis=1).astype(np.int64) * 100000 + duty.sum(axis=1)
    return np.column_stack(
        (score(x), power, delay, filtered, sign, density, relative_power(x))
    )


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def budgets(n, pct):
    return (n * pct + 99) // 100


def select(scores, sizes, deployment):
    n = len(scores)
    groups = np.repeat(np.arange(len(sizes)), sizes)
    valid = np.arange(n) - (sizes.cumsum() - sizes)[groups] >= 12
    ties = np.full(n, -1)
    if deployment is None:
        ties[valid] = np.random.default_rng(TIE_SEED).permutation(valid.sum())
    else:
        for unit in np.unique(deployment):
            here = (deployment == unit) & valid
            ties[here] = np.random.default_rng(TIE_SEED).permutation(here.sum())
    assert np.isfinite(scores).all() and len(scores) == sizes.sum()
    eligible = np.flatnonzero(valid)
    order = np.lexsort((ties[valid], -scores[valid]))
    ids = groups[valid]
    order = order[np.argsort(ids[order], kind="stable")]
    sizes = np.bincount(ids, minlength=len(sizes))
    rank = np.arange(len(ids)) - np.repeat(sizes.cumsum() - sizes, sizes)
    for pct in BUDGETS:
        keep = np.zeros(n, bool)
        keep[eligible[order]] = rank < np.repeat(budgets(sizes, pct), sizes)
        assert np.array_equal(
            np.bincount(groups[keep], minlength=len(sizes)), budgets(sizes, pct)
        )
        yield pct, keep


def seal(values, sizes, out, deployment=None):
    masks = {}
    with (out / "seals.csv").open("x", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["method", "budget", "selected", "sha256"])
        for method, scores in values.items():
            for pct, mask in select(scores, sizes, deployment):
                masks[f"{method}_{pct}"] = mask
                writer.writerow(
                    [method, pct, mask.sum(), hashlib.sha256(mask).hexdigest()]
                )
    np.savez(out / "queues.npz", **masks)


def recordings(path, group):
    if group == 2:
        with path.open("rb") as raw:
            for start, stop, sha in CHUNKS:
                raw.seek(start)
                assert hashlib.sha256(raw.read(stop - start)).hexdigest() == sha
        with ZipFile(path) as archive:
            members = sorted(archive.namelist())
            for site in SETS[group]:
                prefix = f"{ROOT}/audio/{site}/"
                yield (
                    site,
                    (
                        (Path(p).stem, archive.read(p))
                        for p in members
                        if p.startswith(prefix) and p.endswith(".wav")
                    ),
                )
    else:
        assert digest(path) == DIGESTS[group]
        with tarfile.open(path) as archive:
            members = sorted(m.name for m in archive if m.name.endswith(".flac"))
            for site in SETS[group]:
                yield (
                    site,
                    (
                        (Path(p).stem, archive.extractfile(p).read())
                        for p in members
                        if Path(p).parent.name == site
                    ),
                )


def measure(audio, sizes):
    flags = np.empty(audio.shape, bool)
    scores = np.empty((len(audio), len(NAMES)))
    for start, n in zip(sizes.cumsum() - sizes, sizes, strict=True):
        for i in range(start, start + n, 60):
            block = slice(i, min(i + 60, start + n))
            flags[block], y = encode(audio[block])
            scores[block] = controls(audio[block], flags[block], y)
    del audio
    packed = np.packbits(flags)
    rng = np.random.default_rng(TIE_SEED)
    values = dict(zip(NAMES, scores.T, strict=True))
    for label in ("bits", "scrambled"):
        result = np.empty(len(flags), dtype=np.int64)
        for start in range(0, len(flags), 4096):
            block = flags[start : start + 4096]
            if label == "scrambled":
                # All windows begin one sample past a multiple of ten.
                alt = block.copy()
                alt[:, 1:491] = rng.permuted(
                    block[:, 1:491].reshape(-1, 10), axis=1
                ).reshape(len(block), 490)
                alt[:, 491:] = rng.permuted(block[:, 491:], axis=1)
                assert np.array_equal(windows(alt), windows(block))
                block = alt
            length = len(block)
            if length % 2:
                block = np.vstack([block, np.zeros(500, bool)])
            result[start : start + length] = bit_scores(np.packbits(block))[:length]
        values[label] = result
    values = {name: values[name] for name in ("bits", *NAMES, "scrambled")}
    return packed, values


def replay(folder, recordings):
    folder.mkdir()
    sizes = []
    names = set()
    parts = []
    with (folder / "files.csv").open("x") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["file", "samples", "clips", "sha256"])
        for name, raw in recordings:
            assert name not in names
            names.add(name)
            wave, rate = sf.read(io.BytesIO(raw))
            assert wave.ndim == 1 and rate == 250
            assert np.isfinite(wave).all()
            n = len(wave) // (5 * rate)
            writer.writerow([name, len(wave), n, hashlib.sha256(raw).hexdigest()])
            sizes.append(n)
            if n:
                parts.append(
                    resample_poly(
                        wave[: n * 5 * rate].reshape(n, -1), 100, rate, axis=1
                    )
                )
    sizes = np.array(sizes)
    audio = np.vstack(parts)
    del parts
    assert audio.shape == (sum(sizes), 500)
    packed, values = measure(audio, sizes)
    seal(values, sizes, folder)
    with (folder / "inventory.csv").open("x") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "deployment",
                "files",
                "clips",
                "eligible",
                "usable_files",
                "packed",
                "compressed",
                "payload_sha256",
                "files_sha256",
                "seals_sha256",
            ]
        )
        writer.writerow(
            [
                folder.name,
                len(sizes),
                sizes.sum(),
                np.maximum(sizes - 12, 0).sum(),
                (sizes > 12).sum(),
                len(packed),
                len(zlib.compress(packed)),
                hashlib.sha256(packed).hexdigest(),
                digest(folder / "files.csv"),
                digest(folder / "seals.csv"),
            ]
        )
    print(folder.name, len(sizes), len(audio), flush=True)
    return len(sizes)


def run(group, archive, out):
    with (HERE / "inventory.csv").open() as source:
        expected = {row["deployment"]: row for row in csv.DictReader(source)}
    out.mkdir(exist_ok=True, parents=True)
    for name, items in recordings(archive, group):
        folder = out / name
        assert replay(folder, items) == SETS[group][name]
        with (folder / "inventory.csv").open() as source:
            row = next(csv.DictReader(source))
        for key in row:
            if key != "compressed":
                assert row[key] == expected[name][key], (name, key)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", type=int, choices=range(3))
    parser.add_argument("archive", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.group, args.archive, args.out)
