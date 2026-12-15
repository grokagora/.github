"""Cache the DE440s ephemeris used by the catalog and dynamics checks."""

import hashlib
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
RAW = HERE / ".raw"
KERNEL = "https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp"
SHA256 = "c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2"


def kernel():
    RAW.mkdir(exist_ok=True)
    file = RAW / "de440s.bsp"
    if not file.exists():
        data = subprocess.check_output(["curl", "-fsSL", "--max-time", "120", "--retry", "2", KERNEL])
        if hashlib.sha256(data).hexdigest() != SHA256:
            raise ValueError("Unexpected DE440s download")
        file.write_bytes(data)
    if hashlib.sha256(file.read_bytes()).hexdigest() != SHA256:
        raise ValueError("DE440s differs from the original kernel")


if __name__ == "__main__":
    kernel()
