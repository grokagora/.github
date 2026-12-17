# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Model local contacts for the heat-flow comparison without using temperature data.

Use the S15 PSE position and the S17 ALSEP central station from the LROC table
https://www.lroc.asu.edu/data/support/downloads/2016_LROC_Coordinates_of_Human_Features.pdf
as proxies for the nearby probes. Times are geometric UTC at the lunar surface.
"""

import argparse

from eclipse import HEADER, SITES, event, kernels, save, windows

DATES = {
    "1971-08-06": "S15", "1972-01-30": "S15",
    "1974-06-04": "S17", "1974-11-29": "S17",
    "1975-05-25": "S17", "1975-11-18": "S17",
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    kernels()
    SITES["S17"] = (20.1923, 30.7655, -2622, "1972-12-12")
    results = [event(day, origin, kind, DATES[day])[0]
               for day, origin, kind in windows() if day in DATES]
    save("heat", HEADER, results, args.check)
