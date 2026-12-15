"""Verify the frozen neighbor study and recompute the matched-date decisions."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from check import check

LOCKS = {
    "protocol.md": "88871d14b1b2c365c4c90b484db36a30e16b47aff313eb6b4c08d8a7bbc8cd7c",
    "schedule.py": "54b6568f5e88271e9cae7d6b5b5de0b2f2885b100daffd7ab4535d58d9861f42",
    "survey.py": "27c1e9e13fba9edd8bb2f3dd3d293e29b2ca25db045c0d943180218274237c6d",
    "picks.csv": "883eb9a59632eea9b6ce97f5449ad76b7c90534e94e2c5eeefeacb6372640b09",
    "catalog.csv": "e49d2e1da7e5cd5c80aef2241fe2f5e4628502ec02167eb78f4aa7db526f7ccb",
}

if __name__ == "__main__":
    check(HERE, LOCKS, 108)
