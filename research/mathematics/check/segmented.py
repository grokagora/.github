"""Cross out the nine-prime sieve in blocks and hash the ordered survivors."""
import hashlib
import subprocess
import tempfile
from math import gcd, prod
from pathlib import Path

from direct import congruences

PRIMES = (5, 7, 11, 13, 17, 19, 23, 29, 31)
SIZE = prod(PRIMES)


def marks():
    for p in PRIMES:
        yield -pow(24, -1, p) % p, p
    for residue, modulus in congruences(24 * SIZE):
        g = gcd(24, modulus)
        if (residue - 1) % g:
            continue
        step = modulus // g
        yield (residue - 1) // g * pow(24 // g, -1, step) % step, step


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        exe = Path(work) / "cross"
        subprocess.run(["c++", "-std=c++17", "-O3", str(Path(__file__).with_suffix(".cpp")),
                        "-o", str(exe)], check=True)
        with tempfile.TemporaryFile(mode="w+") as stream:
            for start, step in sorted(set(marks()), key=lambda pair: pair[1]):
                print(start, step, file=stream)
            stream.seek(0)
            total = 0
            sha = hashlib.sha256()
            with subprocess.Popen([exe, str(SIZE)], stdin=stream, stdout=subprocess.PIPE) as run:
                while data := run.stdout.read(1 << 20):
                    sha.update(data)
                    total += len(data)
                if run.wait():
                    raise SystemExit("Segmented enumeration failed")
            print(24 * SIZE, total // 8, sha.hexdigest())
