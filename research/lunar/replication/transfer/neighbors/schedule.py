"""Form a complete paired calendar from the previously frozen expanded catalog."""

import csv
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
TRAIN = {"1976-184-0314", "1976-211-0435", "1976-238-1756", "1977-035-2140"}
with (HERE / "../../../events.csv").open() as source:
    ANCHORS = [
        row["event"] for row in csv.DictReader(source)
        if row["event"] > "1975-221-2359" and row["updated"] == "A" and row["cluster"] == "7"
        and row["grade"] in {"A", "B"} and row["event"] not in TRAIN
    ]
KNOWN = ANCHORS[:3]
DAYS = {
    (datetime.strptime(event, "%Y-%j-%H%M") + timedelta(days=block + delta)).strftime("%Y-%j"):
    (event[:8], "target" if block == 0 else "control")
    for event in ANCHORS for block in (0, 7) for delta in (1, 2)
}
DATES = [*DAYS, *(key[:8] for key in KNOWN)]
