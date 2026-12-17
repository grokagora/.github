"""Reproduce the Sun direction and check the scale of the mapped EVA-2 stop.

LROC site coordinates: https://lroc.im-ldi.com/images/938
LROC map: https://data.lroc.im-ldi.com/lroc/view_rdr/SHAPEFILE_APOLLO_14
Map method: 2021 abstract, https://www.hou.usra.edu/meetings/planetdata2021/pdf/7062.pdf
A mapped stop has up to 8 m positional error away from video coverage. These
relative offsets are from the mapped central station, not the small detector.
"""

import csv
import hashlib
import io
import math
import struct
import subprocess
from urllib.parse import urlencode
from zipfile import ZipFile

MAP = ("https://pds.lroc.im-ldi.com/data/LRO-L-LROC-5-RDR-V1.0/"
       "LROLRC_2001/EXTRAS/SHAPEFILE/APOLLO_14/APOLLO_")
HASHES = {
    "14-2_CDR_PTS.ZIP": "a9890970ee57f27423408ac4d63a65fea213a8ab0943b058e34eff98305b9d2a",
    "14-2_LMP_PTS.ZIP": "d5fe18f5d9008baefdc7f487130d5aed403eb8b72f0efc05b37398aced99489b",
    "14_EQUIPMENT.ZIP": "73bd8c0d734f49431998e65986544faf2a067e5fde4d844d12244dc2020dea64",
    "14-2_DETAILED_TRANSCRIPT.CSV": "b71866256a18963ce776885c40a6a7aa587a0d585b23f1b39102d2ffd22f7f92"
}


def fetch(url):
    return subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "90", url])


def data(name):
    raw = fetch(MAP + name)
    if hashlib.sha256(raw).hexdigest() != HASHES[name]:
        raise ValueError(f"Archive changed for {name}")
    return raw


def points(name):
    with ZipFile(io.BytesIO(data(name + ".ZIP"))) as z:
        dbf = z.read("APOLLO_" + name + ".DBF")
        shp = z.read("APOLLO_" + name + ".SHP")
    count, header, size = struct.unpack_from("<IHH", dbf, 4)
    if struct.unpack_from("<I", shp, 32)[0] != 1 or len(shp) != 100 + 28 * count:
        raise ValueError("Expected fixed-size point records")
    fields = [(dbf[i:i + 11].split(b"\0")[0].decode(), dbf[i + 16])
              for i in range(32, header - 1, 32)]
    for i in range(count):
        pos = header + i * size
        if dbf[pos] != 32:
            raise ValueError(f"Unexpected record in {name}")
        row = {}
        pos += 1
        for key, width in fields:
            row[key] = dbf[pos:pos + width].decode("cp1252").strip()
            pos += width
        yield row, struct.unpack_from("<dd", shp, 112 + 28 * i)


def locations():
    x0, y0 = next(xy for row, xy in points("14_EQUIPMENT") if row["Equipment"] == "Central Station")
    calls = csv.DictReader(io.StringIO(data("14-2_DETAILED_TRANSCRIPT.CSV").decode("cp1252")))
    for call in calls:
        if call["CDR_ID"] == "950" or call["CDR_Status"] == "departs ALSEP site":
            print(call["GET_Hour"], call["GET_Minute"], call["GET_Second"], call["CDR_Status"])
    for role in ("CDR", "LMP"):
        offsets = [(row["ID"], x-x0, y-y0) for row, (x, y) in points(f"14-2_{role}_PTS")
                   if "134:57:00" <= row["G_E_Time"] <= "134:59:47"]
        distances = [math.hypot(e, n) for _, e, n in offsets]
        print(f"{role} nominal mapped separations, {len(offsets)} marks: "
              f"{min(distances):.2f} to {max(distances):.2f} m")
        if role == "CDR":
            for ident, east, north in offsets:
                print(f"ID {ident} from central station: east {east:+.2f} m, north {north:+.2f} m")


def illumination(coords, start, stop):
    query = {"COMMAND": "10", "CENTER": "coord@301", "COORD_TYPE": "GEODETIC",
                 "SITE_COORD": coords, "START_TIME": start,
                 "STOP_TIME": stop, "STEP_SIZE": "1 m", "QUANTITIES": "4,20"}
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?format=text&" + urlencode(
        {key: f"'{value}'" for key, value in query.items()})
    result = fetch(url).decode()
    print(url)
    print("UT,azimuth_deg,elevation_deg,north_m_per_m_east,up_m_per_m_east")
    for line in result.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines():
        _, ut, _, bearing, elevation, *_ = line.split()
        az, el = map(math.radians, (float(bearing), float(elevation)))
        print(f"{ut},{bearing},{elevation},{1/math.tan(az):.6f},{math.tan(el)/math.sin(az):.6f}")


if __name__ == "__main__":
    locations()
    illumination("-17.47768,-3.64419,-1.064", "1971-02-06 11:58", "1971-02-06 12:06")
    illumination("3.62991,26.13406,-2.624", "1971-08-01 17:09", "1971-08-01 17:13")
