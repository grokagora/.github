"""Catalog keys fixed in protocol.md."""

from datetime import datetime, timedelta

CONTROLS = (
    "1976-073-1320", "1976-102-1251", "1976-130-1544", "1976-234-0537",
    "1976-266-0837", "1976-294-0233", "1977-091-1507", "1977-202-1158",
)
GAPS = ("1975-330", "1975-358", "1976-020", "1977-063")
SEARCH = tuple(
    (datetime.strptime(day, "%Y-%j") + timedelta(days=delta)).strftime("%Y-%j")
    for day in GAPS for delta in range(-2, 3)
)
