"""Read selected miniSEED hours from Caltech's Apollo 17 LSPE ZIP64 archive."""

import io
import struct
import subprocess
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256

from clock_io import HERE, rows, save

CACHE = HERE / ".raw" / "lspe"
URL = "https://data.caltech.edu/api/records/d7mk4-f8t44/files/LSPE_sac_hourly.zip/content"
OFFSET = 15_977_531_939
SIZE = 15_981_002_384
INDEX_SHA = "193deb8e4ea5565c0c685e0d9079625a513c3d76db76a071b40114b739bff160"


def retrieve(path, start, stop):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        args = [
            "curl",
            "-fsSL",
            "--max-time",
            "75",
            "--retry",
            "3",
            "--range",
            f"{start}-{stop - 1}",
            "--max-filesize",
            str(stop - start),
            URL,
        ]
        block = subprocess.check_output(args)
        if len(block) != stop - start:
            raise ValueError(f"Incomplete range for {path.name}")
        path.write_bytes(block)
    return path.read_bytes()


def directory():
    block = retrieve(CACHE / "index", OFFSET, SIZE)
    if sha256(block).hexdigest() != INDEX_SHA:
        raise ValueError("Archive index changed")
    # Rebase the two archive-wide ZIP64 pointers for this directory-only view.
    index = bytearray(block)
    struct.pack_into("<Q", index, len(index) - 34, len(index) - 98)
    struct.pack_into("<Q", index, len(index) - 50, 0)
    with zipfile.ZipFile(io.BytesIO(index)) as archive:
        return {
            info.filename.rsplit("/", 1)[-1]: info for info in archive.infolist() if not info.is_dir()
        }


def waveform(record):
    path = CACHE / record.filename.rsplit("/", 1)[-1]
    left = record.header_offset
    if record.compress_type != zipfile.ZIP_DEFLATED:
        raise ValueError("Unexpected compression")
    # Allow for local headers and descriptors. Decompress only the indexed payload.
    block = retrieve(path, left, min(SIZE, left + record.compress_size + 256))
    if block[:4] != b"PK\x03\x04":
        raise ValueError(f"Incorrect offset for {path.name}")
    name, extra = struct.unpack_from("<HH", block, 26)
    if block[30 : 30 + name].decode() != record.filename:
        raise ValueError(path.name)
    offset = 30 + name + extra
    payload = zlib.decompress(block[offset : offset + record.compress_size], -15)
    if len(payload) != record.file_size or zlib.crc32(payload) != record.CRC:
        raise ValueError(f"Corrupt miniSEED record {path.name}")
    return payload


def targets():
    dates = {r["midnight"] for r in rows("between_ratio.csv")}
    return [
        r
        for r in rows("between_hours.csv")
        if r["midnight"] in dates and r["mid"] and "1976-08-15" <= r["center"] < "1977-04-24"
    ]


def filenames(center):
    t = datetime.fromisoformat(center)
    for k in (-1, 0):
        dt = t + timedelta(hours=k)
        for geo in (3, 4):
            yield f"{dt:%Y%m%d}_17Geo{geo}_{dt:%H}_ID"


def main():
    lookup = directory()
    names = sorted({s for r in targets() for s in filenames(r["center"])})
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {s: pool.submit(waveform, lookup[s]) for s in names if s in lookup}
        result = []
        for i, s in enumerate(names):
            if s not in lookup:
                result.append([s, 0, ""])
                continue
            raw = jobs[s].result()
            result.append([s, len(raw), sha256(raw).hexdigest()])
            if i % 16 == 0:
                print(i, "of", len(names), flush=True)
    save("ground_archive.csv", "file bytes sha256", result)


if __name__ == "__main__":
    main()
