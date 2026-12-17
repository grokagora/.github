"""Replay the continuous terminal segment of JAXA Apollo work tape 8107."""
import argparse
import csv
import hashlib
import io
import struct
import sys
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from typing import NamedTuple

URL = "https://data.darts.isas.jaxa.jp/pub/apollo/pse/wtns/wtn.21.4"
SHA256 = "e5b8f3a56d1ed2dcc468c4eba52c481825556d0d79bf3f4ade5d216d44bf056b"
BLOCK = struct.Struct(">24I")
EPOCH = datetime(1976, 12, 31)  # January 1 is day 1 on this tape.
START_MS = int((datetime(1977, 9, 30, 16, 30) - EPOCH).total_seconds() * 1000)
SITES = {1: 12, 2: 15, 3: 16, 4: 14, 5: 17}
SITE_BITS = {12: 0b010, 14: 0b110, 15: 0b011, 16: 0b001, 17: 0b100}
CV_WORD = {12: 46, 14: 5, 15: 46, 16: 46, 17: 7}


class Frame(NamedTuple):
    record: int
    ms: int
    count: int
    data: tuple

    def word(self, n):
        block, slot = divmod(n - 1, 3)
        return (self.data[2 + block] >> (22 - 11 * slot)) & 1023

    def utc(self):
        time = EPOCH + timedelta(milliseconds=self.ms)
        return time.isoformat(timespec="milliseconds") + "Z"


def decode(data):
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("Unexpected SHA-256 for wtn.21.4")
    if data[:16] != data[16:32] or struct.unpack_from(">5H", data) != (3, 0x14E5, 5, 8107, 1977):
        raise ValueError("Unexpected work tape header")

    pad = 60 * BLOCK.size
    if data[-pad:] != b"\x11" * pad:
        raise ValueError("Unexpected end padding")
    sites = {site: [] for site in SITE_BITS}
    for record, raw in enumerate(BLOCK.iter_unpack(memoryview(data)[32:-pad])):
        hi, lo, sync = raw[:3]
        ms = ((hi & 0x7FFFFFFF) << 4) | (lo >> 28)
        if ms < START_MS:
            continue
        site = SITES[(lo >> 21) & 7]
        count = (sync >> 1) & 127
        frame = Frame(record, ms, count, raw)
        if hi >> 31 or not lo & (1 << 17) or sync >> 8 != 0xE241D9 or count >= 90:
            raise ValueError(f"Bad time, lock, sync or counter in record {record}")
        # The downlink independently encodes the station across frames 3, 4 and 5.
        mode = (SITE_BITS[site] >> (5 - count)) & 1 if 3 <= count <= 5 else int(count == 1)
        if sync & 1 != mode or frame.word(33) > 255:
            raise ValueError(f"Bad ALSEP ID, mode or housekeeping in record {record}")
        frames = sites[site]
        if frames:
            prev = frames[-1]
            if count != (prev.count + 1) % 90 or not 600 <= ms - prev.ms <= 608:
                raise ValueError(f"Discontinuity before record {record}")
        frames.append(frame)
    return sites


def seismic_words(site):
    even = set(range(4, 65, 2))
    if site == 17:
        return sorted(even)
    lp = {n + axis for n in (9, 25, 41, 57) for axis in (0, 2, 4)}
    other = {12: {46, 56}, 14: {56}, 15: {24, 46, 56}, 16: {46, 56}}
    return sorted(lp | (even - other[site]))


def summarize(site, frames, writer):
    cv = CV_WORD[site]
    # Table 5.1-3 lists 177 as unassignable. Valid CV has two leading zeros and MAP=1.
    commands = []
    for i, frame in enumerate(frames):
        value = frame.word(cv)
        if value < 255 and value & 1:
            commands.append((i, value >> 1))
    standby = 0o53 if site == 17 else 0o37
    stop, = [i for i, code in commands if code == standby]
    sensor = "LSG" if site == 17 else "PSE"

    def row(event, f, word, channel, code="", samples="", distinct=""):
        writer.writerow((site, event, f.utc(), f.record, f.count, word, channel,
                         f.word(word), code, samples, distinct))

    def hk(channel):
        return [f for f in frames if f.count == channel]

    def bracket(i, channel, name):
        samples = hk(channel)
        before = [f for f in samples if f.ms < frames[i].ms]
        after = [f for f in samples if f.ms >= frames[i].ms]
        row("before_" + name, before[-1], 33, name)
        row("after_" + name, after[0], 33, name)
        return after

    row("standby", frames[stop], cv, sensor, f"{standby:03o}")
    words = seismic_words(site)
    # Work backward from the tape end before comparing the waveform transition to CV.
    for i in range(len(frames) - 1, -1, -1):
        active = [w for w in words if frames[i].word(w) != 1023]
        if active:
            break
    if not active or i not in (stop - 1, stop):
        raise ValueError(f"Unexpected {sensor} transition at Apollo {site}")
    row("last_non_1023", frames[i], active[-1], sensor)
    row("first_all_1023", frames[i + 1], words[0], sensor,
        samples=(len(frames) - i - 1) * len(words), distinct=1)
    if site == 17:
        bracket(stop, 14, "AB5")
        bracket(stop, 69, "AG10")
        lsp, = [j for j, code in commands if code == 0o57]
        row("profiling_off", frames[lsp], cv, "LSPE", "057")
        bracket(lsp, 73, "AB11")
        status = hk(73)
        row("last_status", status[-1], 33, "AB11", samples=len(status),
            distinct=len({f.word(33) for f in status}))
    else:
        bracket(stop, 12, "AB4")
    if site == 15:
        heater, = [j for j, code in commands if code == 0o41]
        row("heater_off", frames[heater], cv, "PSE", "041")
        bracket(heater, 12, "heater_AB4")
    if site == 16:
        values = [f.word(17) for f in frames[stop:]]
        row("last_magnetometer", frames[-1], 17, "LSM", samples=len(values),
            distinct=len(set(values)))
    if site in (12, 14, 15):
        off = [j for j, code in commands if code == 0o31]
        if off:
            j, = off
            row("solar_off", frames[j], cv, "DDE", "031")
        for channel, name in ((84, "AX4"), (26, "AX5"), (41, "AX6")):
            samples = bracket(off[0], channel, name) if off else hk(channel)
            values = [f.word(33) for f in samples]
            if (off and any(values)) or (not off and not all(values)):
                raise ValueError(f"Unexpected solar output at Apollo {site} {name}")
            row("last_cell", samples[-1], 33, name, samples=len(values),
                distinct=len(set(values)))
        row("last_temperature", hk(30)[-1], 33, "AX2")

    last, code = commands[-1]
    row("last_verification", frames[last], cv, "CV", f"{code:03o}")
    row("last_frame", frames[-1], 33, "HK", samples=len(frames))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tape", type=Path, help="Local copy of wtn.21.4 (default: download)")
    parser.add_argument("--check", action="store_true", help="Compare against last.csv")
    args = parser.parse_args()
    if args.tape:
        data = args.tape.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=90) as response:
            data = response.read()
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("apollo", "event", "frame_utc", "record", "frame_count", "word",
                     "channel", "raw_decimal", "command_octal", "samples", "distinct"))
    for site, frames in decode(data).items():
        summarize(site, frames, writer)
    result = output.getvalue().encode("ascii")
    if args.check:
        if result != Path(__file__).with_name("last.csv").read_bytes():
            sys.exit("Replay differs from last.csv")
        print("Verified tape SHA-256, frame sequence, transitions and last.csv")
    else:
        sys.stdout.buffer.write(result)


if __name__ == "__main__":
    main()
