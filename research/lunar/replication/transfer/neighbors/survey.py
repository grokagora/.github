# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Apply the locked transfer analysis to the neighbor calendar."""

import sys
from pathlib import Path

from schedule import DATES, DAYS, KNOWN

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import transfer
from run import save


def save_local(path, *args):
    save("transfer/neighbors/" + Path(path).name, *args)


def configure():
    transfer.DATES = DATES
    transfer.DAYS = DAYS
    transfer.KNOWN = KNOWN
    transfer.CACHE = HERE / ".raw" / "iris"
    transfer.HERE = HERE
    transfer.save = save_local


if __name__ == "__main__":
    configure()
    transfer.main()
