# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Compare the Apollo 14 skyline with two early ALSEP reports at the same site."""

from datetime import datetime, timedelta

from eclipse import SITES, et, kernels
from scipy.optimize import brentq
from terrain import HERE, contacts, skyline, sun_position


def main():
    kernels()
    location, profile = skyline("S14", SITES["S14"], HERE / ".raw")
    sun = sun_position(location)
    for stamp in ("1971-03-06T08:12", "1971-04-04T21:44"):
        reported = datetime.fromisoformat(stamp)
        time = et(reported)
        center = brentq(lambda epoch: sun(epoch)[1], time - 86400, time)
        _, first, _, _ = contacts(center, sun, profile)
        smooth = reported + timedelta(seconds=round(center - time))
        modeled = reported + timedelta(seconds=round(first - time))
        print(stamp, smooth, modeled, "report minus model (min)", round((time - first) / 60, 2))


if __name__ == "__main__":
    main()
