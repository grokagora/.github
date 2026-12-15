"""Rebuild the reduced NOAA observations from the CO-OPS archive."""

import csv
import io
import time
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from run import SITES, YEARS, SLOTS

API = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"


def june(year, station):
    query = urlencode(dict(
        product="water_level", application="Grokagora", begin_date=f"{year}0601",
        end_date=f"{year}0630", datum="MSL", station=station, time_zone="gmt",
        units="metric", format="csv",
    ))
    with urlopen(f"{API}?{query}", timeout=45) as response:
        rows = csv.reader(io.StringIO(response.read().decode()), skipinitialspace=True)
    if next(rows)[:2] != ["Date Time", "Water Level"]:
        raise ValueError(f"Unexpected NOAA response for {station} in {year}")
    start = datetime(year, 6, 1)
    levels = [""] * SLOTS
    previous = -1
    for stamp, value, _, inferred, flat, rate, limit, quality in rows:
        minutes = (datetime.fromisoformat(stamp) - start).total_seconds() / 60
        index = int(minutes // 6)
        if minutes % 6 or not previous < index < SLOTS:
            raise ValueError(f"Invalid timestamp {stamp}")
        previous = index
        if quality.strip() != "v" or not value or any(f != "0" for f in (inferred, flat, rate, limit)):
            continue
        levels[index] = int(Decimal(value) * 1000)
    if levels.count("") == SLOTS:
        raise ValueError(f"No usable observations for {station} in {year}")
    return levels


def collect():
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["year", "slot", *SITES])
    for year in YEARS:
        columns = []
        for station in SITES:
            series = june(year, station)
            print(year, station, "excluded or missing", series.count(""), flush=True)
            columns.append(series)
            time.sleep(0.25)
        writer.writerows((year, slot, *values) for slot, values in enumerate(zip(*columns)))
    Path(__file__).with_name("levels.csv").write_text(buf.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    collect()
