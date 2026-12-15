"""Cache only the 192 preselected public ZTF science cutouts."""

import csv
import gzip
import http.client
import ssl
import time
from pathlib import Path

from astropy.io import fits

HERE = Path(__file__).resolve().parent
CACHE = HERE / ".cutouts"
BASE = "https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci"


def rows():
    with (HERE / "forecast.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


def url(row, compressed=False):
    stamp = row["stamp"]
    filename = (f"ztf_{stamp}_{int(row['field']):06}_{row['filter']}"
                f"_c{int(row['ccd']):02}_o_q{row['qid']}_sciimg.fits")
    return (f"{BASE}/{stamp[:4]}/{stamp[4:8]}/{stamp[8:]}/{filename}"
            f"?center={row['ra']},{row['dec']}&size=140arcsec&gzip={str(compressed).lower()}")


def verify(row, path):
    with fits.open(path) as hdus:
        h = hdus[0].header
        mid = h["OBSJD"] - 2400000.5 + h["EXPTIME"] / 172800
        expected = ["EXPID", "FIELDID", "CCDID", "QID"]
        actual = [int(row[k]) for k in ("expid", "field", "ccd", "qid")]
        if ([h[k] for k in expected] != actual or h["FILTER"] != "ZTF_" + row["filter"][-1]
                or abs(float(row["mjd_mid"]) - mid) * 86400 > 2):
            raise ValueError(f"Incorrect metadata for {row['expid']}")
        info = hdus[0].fileinfo()
        if path.stat().st_size != info["datLoc"] + info["datSpan"]:
            raise ValueError(f"Incomplete file for {row['expid']}")


def fetch(connection, row, compressed=False):
    path = CACHE / f"{row['expid']}.fits"
    if path.exists():
        verify(row, path)
        return
    tmp = path.with_suffix(".part")
    try:
        connection.request("GET", url(row, compressed).removeprefix("https://irsa.ipac.caltech.edu"))
        response = connection.getresponse()
        data = response.read(500001)
        if response.status != 200 or len(data) > 500000:
            raise OSError(f"Unexpected response {response.status}, {len(data)} bytes")
        tmp.write_bytes(gzip.decompress(data) if data.startswith(b"\x1f\x8b") else data)
        verify(row, tmp)
        tmp.rename(path)
    finally:
        tmp.unlink(missing_ok=True)


def fetch_all(queue):
    import certifi

    CACHE.mkdir(exist_ok=True)
    context = ssl.create_default_context(cafile=certifi.where())
    for attempt, timeout in enumerate((10, 15, 20)):
        connection = http.client.HTTPSConnection("irsa.ipac.caltech.edu", timeout=timeout, context=context)
        retry = []
        for row in queue:
            if not (CACHE / f"{row['expid']}.fits").exists():
                time.sleep(0.5)
            try:
                fetch(connection, row, compressed=attempt % 2 == 1)
                print(row["expid"], "verified", flush=True)
            except (OSError, http.client.HTTPException, ValueError, KeyError) as error:
                print(row["expid"], str(error)[:95], flush=True)
                connection.close()
                retry.append(row)
                time.sleep(1.0 + attempt)
        connection.close()
        if not retry:
            return
        queue = retry
    raise SystemExit(f"Could not retrieve {len(queue)} images")


if __name__ == "__main__":
    fetch_all(rows())
