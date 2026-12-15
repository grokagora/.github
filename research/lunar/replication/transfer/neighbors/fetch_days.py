"""Use the transfer downloader with the neighbor calendar and isolated cache."""

import sys
from pathlib import Path

from schedule import DATES

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import acquire


if __name__ == "__main__":
    acquire.ROOT = HERE
    acquire.CACHE = HERE / ".raw" / "iris"
    acquire.DATES = DATES
    acquire.main()
