"""Known A22 examples and checksummed JAXA tracking tapes."""

import argparse
import hashlib
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "transfer"))
import acquire

acquire.CACHE = CACHE = HERE / ".raw"
URL = "https://data.darts.isas.jaxa.jp/pub/apollo/pse/wtns/"
# MD5 values from the JAXA Exabyte file inventory.
TAPES = {
    "1976-101-1830": ("2.31", "1b8ca19d8783a6b35c0807bbd1507125"),
    "1976-156-2332": ("4.17", "7d0e63f4601774caecaf0c825a623faa"),
    "1977-118-1204": ("15.11", "f2f958c1b276c999d4dae8bcc0b31838"),
    "1977-146-1403": ("16.19", "6f21a1bbddee8440258ff909b77fc9b3"),
    "1977-174-0333": ("17.25", "49773ea7711bde55247497adabb1da65"),
    "1977-200-1041": ("18.31", "803d79d99fa2830b05c346f880d37405"),
    "1977-226-1500": ("19.34", "e4ba20bd6ffea99708a0cfe76896ba05"),
    "1977-253-2022": ("21.34", "07b33c891f570e76a885eea968896b7b"),
}
TARGET = ("16.21", "35fc5eb41c818fb7464af00d02200944")


def path(tape):
    return CACHE / f"wtn.{tape}"


def wtn(tape, md5):
    dest = path(tape)
    if not dest.exists():
        time.sleep(0.5)
        part = CACHE / (dest.name + ".part")
        subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "180",
                        "-o", part, URL + dest.name], check=True)
        if hashlib.md5(part.read_bytes()).hexdigest() != md5:
            raise ValueError(f"Tape differs from JAXA inventory: {tape}")
        part.replace(dest)
    return dest


def files(group):
    if group == "align":
        for key in TAPES:
            if key.startswith("1977-"):
                yield acquire.fetch("screen", key[:8])
        yield acquire.fetch("followup", "1977-146")
    elif group == "train":
        for args in TAPES.values():
            yield wtn(*args)
    else:
        yield wtn(*TARGET)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", choices=("align", "train", "target"))
    args = parser.parse_args()
    CACHE.mkdir(exist_ok=True)
    for group in [args.collect] if args.collect else ("align", "train", "target"):
        manifest = HERE / f"{group}.sha256"
        checksums = []
        for source in files(group):
            print(source.name, source.stat().st_size, flush=True)
            checksums.append(f"{hashlib.sha256(source.read_bytes()).hexdigest()}  {source.name}\n")
        if args.collect:
            manifest.write_text("".join(checksums))
        elif manifest.read_text() != "".join(checksums):
            raise ValueError(f"Files in {group} differ from manifest")


if __name__ == "__main__":
    main()
