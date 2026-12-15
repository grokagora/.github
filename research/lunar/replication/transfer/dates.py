"""New transfer dates determined from catalog times only."""

from datetime import datetime, timedelta

REFERENCE = datetime.strptime("1976-184-0314", "%Y-%j-%H%M")
KNOWN = ("1975-058-0321", "1975-085-2207", "1975-113-0800")
DAYS = {
    (REFERENCE + timedelta(days=27.3 * cycle + .75 + block + delta)).strftime("%Y-%j"):
    (cycle, "target" if block == 0 else "control")
    for cycle in range(-24, -18)
    for block in (0, 7)
    for delta in (-1, 0, 1)
}
DATES = [*DAYS, *(key[:8] for key in KNOWN)]
