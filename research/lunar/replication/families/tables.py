"""Look for event, instrument or calibration intervals on 27 May 1977."""

import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import catalog
from prior.run import CACHE, equipment_tables, sources

start = datetime(1977, 5, 27, 17, 42, 47)
end = datetime(1977, 5, 27, 19, 5)
anchor = datetime(1977, 5, 27, 18, 12, 47)
sources(False)
for table, rows in catalog.catalogs():
    print(table, "nearest", min(rows, key=lambda x: abs(x[0]-anchor)))
    for a, b, key, kind in rows:
        if start <= b and a <= end:
            print(table, "overlap", a, b, key, kind)
for r in (CACHE / "levent.1008c").read_text().splitlines():
    if r.startswith(("  77 147 ", "  77 146 1403", "  75 304 2056")):
        print(r.rstrip())
for rows in equipment_tables():
    header = next(rows)
    for row in rows:
        if header[0] == "date":
            if row[0].startswith("1977-05-27"):
                print("command", row[0], row[-1])
        elif row[2][:10] <= "1977-05-27" <= row[3][:10]:
            if datetime.fromisoformat(row[2]) <= end and datetime.fromisoformat(row[3]) >= start:
                print("glitch", row[2], row[3], row[6])
