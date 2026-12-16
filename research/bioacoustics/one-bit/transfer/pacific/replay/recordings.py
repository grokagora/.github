"""Small pinned subset of the OO archive and three whaletracks tables."""

import csv
from base64 import b64decode
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from json import loads
from pathlib import Path
from subprocess import run

import numpy as np

INPUTS = Path(__file__).resolve().parent / "inputs"
GITHUB = "https://api.github.com/repositories/416066716/git/blobs/"
FDSN = "https://service.earthscope.org/fdsnws/dataselect/1/query?network=OO&location=--"
PAIR = ("AXBA1", "HYSB1")
EXTENSION = {
    "2016-01-01",
    "2016-06-19",
    "2017-01-01",
    "2017-12-05",
    "2019-11-23",
    "2020-10-24",
}


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def get(url):
    return run(
        ["curl", "-fsSL", "--retry", "3", "--max-time", "120", url],
        capture_output=True,
        check=True,
    ).stdout


def annotations(cache, offline):
    marks = {}
    for r in rows(INPUTS / "annotations.csv"):
        key = r["source"]
        path = cache / f"{key}.csv"
        if not path.exists():
            if offline:
                raise FileNotFoundError(path)
            data = b64decode(loads(get(GITHUB + r["blob"]))["content"])
            if sha256(data).hexdigest() != r["sha256"]:
                raise ValueError(f"{key} annotation download changed")
            path.write_bytes(data)
        if sha256(path.read_bytes()).hexdigest() != r["sha256"]:
            raise ValueError(f"{key} annotations changed")
        marks[key] = {Decimal(row["time"]) for row in rows(path)}
    marks["HYSB1"] -= marks["AXBA1"]
    windows = {}
    for r in rows(INPUTS / "provenance.csv"):
        epoch = int(datetime.fromisoformat(r["start_utc"]).timestamp())
        windows[epoch] = ("original", r["station"], set())
    for name, picks in marks.items():
        for t in picks:
            if (
                name == "extension"
                and datetime.fromtimestamp(int(t), UTC).date().isoformat()
                not in EXTENSION
            ):
                continue
            start = int(t) // 600 * 600
            if name == "extension":
                windows.setdefault(start, ("additional", "HYSB1", set()))
            if windows[start][1] != ("HYSB1" if name == "extension" else name):
                raise ValueError("Annotation outside station window")
            windows[start][2].add(int(t) % 3600 // 5)
    return windows


def decode(path, site, channel, start):
    import mseedlib

    pcm = np.empty(720000, dtype="<i4")
    seen = np.zeros(pcm.size, bool)
    origin = int(start.timestamp()) * 10**9
    expected = f"FDSN:OO_{site}__{'_'.join(channel)}"
    with mseedlib.MS3RecordReader(str(path), unpack_data=True) as src:
        for record in src:
            i, offset = divmod(record.starttime - origin, 5_000_000)
            n = record.numsamples
            if not n and i == pcm.size:
                continue
            j = i + n
            if (
                record.sourceid != expected
                or record.sampletype != "i"
                or abs(record.samprate - 200) > 0.001
            ):
                raise ValueError(f"{path.name} unexpected source or sample rate")
            if offset or i < 0 or j > pcm.size + 1 or seen[i:j].any():
                raise ValueError(f"{path.name} off-grid or duplicate samples")
            # EarthScope can include the first sample of the following UTC hour.
            pcm[i:j] = record.np_datasamples[: min(j, pcm.size) - i]
            seen[i:j] = True
    if not seen.all():
        raise ValueError(f"{path.name} incomplete hour")
    return pcm.reshape(720, 1000)


def waveform(row, cache, local, offline):
    site, c = row["station"], row["channel"]
    start = datetime.fromisoformat(row["utc"])
    stamp = start.strftime("%Y%m%dT%H")
    temp = None
    if local:
        paths = [p / site / c / f"{stamp}.npy" for p in local]
        (path,) = [p for p in paths if p.is_file()]
        pcm = np.load(path, allow_pickle=False)
    else:
        path = cache / f"{site}-{c}-{stamp}.mseed"
        if not path.exists():
            if offline:
                raise FileNotFoundError(path)
            stop = start + timedelta(hours=1)
            url = f"{FDSN}&station={site}&channel={c}&starttime={start:%Y-%m-%dT%H:00:00}&endtime={stop:%Y-%m-%dT%H:00:00}"
            temp = path.with_suffix(".part")
            temp.write_bytes(get(url))
            pcm = decode(temp, site, c, start)
        else:
            pcm = decode(path, site, c, start)
    if (
        pcm.dtype != np.dtype("<i4")
        or pcm.shape != (720, 1000)
        or sha256(pcm.tobytes()).hexdigest() != row["pcm_sha256"]
    ):
        raise ValueError(f"PCM mismatch for {site} {c} {stamp}")
    if temp is not None:
        temp.replace(path)
    return pcm
