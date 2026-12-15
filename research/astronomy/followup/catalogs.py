"""Repeat the external catalog screens on the candidate fields."""

import argparse
import os
import subprocess
from urllib.parse import urlencode

FIELDS = [
    ("2015-11-28_02:26:44", "02-23-40.13", "10-21-07.9"),
    ("2016-07-24_10:06:00", "02-36-54.3", "11-28-53.7"),
    ("2014-12-29_07:14:33", "08-52-44.96", "20-18-50.45"),
]
SQL = """select m.exposure,m.measid,m.ra,m.dec,m.mag_auto,m.magerr_auto,m.flags,o.ndet
from nsc_dr2.object o join nsc_dr2.meas m on o.id=m.objectid
where q3c_radial_query(o.ra,o.dec,35.91735,10.35214,0.0007)
or q3c_radial_query(o.ra,o.dec,39.2262784,11.4815982,0.0007)
or q3c_radial_query(o.ra,o.dec,133.187157,20.31408,0.0007)"""


def request(endpoint, params, headers=""):
    url = endpoint + "?" + urlencode(params)
    return subprocess.check_output(["curl", "-sS", "--max-time", "120", "--header", "@-", url],
                                   input=headers, text=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nsc", action="store_true")
    if parser.parse_args().nsc:
        token = os.environ.get("DATALAB_TOKEN")
        if not token:
            raise SystemExit("Set DATALAB_TOKEN to the Data Lab client's public ANON_TOKEN")
        text = request("https://datalab.noirlab.edu/query/query",
                       {"sql": SQL, "ofmt": "csv", "out": "", "async": False, "drop": False},
                       f"X-DL-AuthToken: {token}\n")
        if not text.startswith("exposure,measid,"):
            raise SystemExit("NSC service is at capacity" if "too many clients" in text
                             else "NSC query did not return a catalog")
        print(text)
    else:
        for date, ra, dec in FIELDS:
            print(request("https://ssd-api.jpl.nasa.gov/sb_ident.api", {
                "mpc-code": "W84", "obs-time": date, "sb-class": "TNO,CEN",
                "fov-ra-center": ra, "fov-dec-center": dec,
                "fov-ra-hwidth": 0.1, "fov-dec-hwidth": 0.1,
                "two-pass": "true", "suppress-first-pass": "true", "req-elem": "false",
            }))
