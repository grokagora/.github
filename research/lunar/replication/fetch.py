"""Cache selected Apollo station-days from NASA PDS and verify the downloads."""

import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
CACHE = ROOT / ".raw"
URL = "https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-apollo_pse/data/xa/"
STATION = "stationxml.xa.0.sxml"
TRAINING = ("1976-184-0314", "1976-211-0435", "1976-238-1756", "1977-035-2140")


def download(url):
    return subprocess.check_output(
        ["curl", "-fsSL", "--retry", "2", "--max-time", "75", url]
    )


def fetch(name, expected):
    if name == STATION:
        url = URL + "metadata/" + name
    else:
        _, station, _, _, year, day, _, _ = name.split(".")
        url = URL + f"continuous_waveform/{station}/{year}/{day}/{name}"
    path = CACHE / name
    if not path.exists():
        raw = download(url)
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"Unexpected data at {url}")
        path.write_bytes(raw)
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Checksum mismatch for {name}")


def main():
    CACHE.mkdir(exist_ok=True)
    for spec in (ROOT / "sha256.txt", ROOT / "earlier/sha256.txt"):
        for line in spec.read_text().splitlines():
            digest, name = line.split()
            fetch(name, digest)


if __name__ == "__main__":
    main()
