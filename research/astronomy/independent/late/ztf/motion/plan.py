"""Select all remaining ZTF science images with room for the control grid."""

import csv
import io
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
INVENTORY = runpy.run_path(str(PARENT / "run.py"))


def manifest():
    with (PARENT / "forecast.csv").open(newline="") as stream:
        previous = {row["expid"] for row in csv.DictReader(stream)}
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow("year stamp field filter ccd qid expid mjd_mid ra dec seeing edge_arcsec r_limit weight fold".split())
    with (PARENT / "inventory.csv").open(newline="") as stream:
        for r in csv.DictReader(stream):
            if r["expid"] in previous or not INVENTORY["eligible"](r) or float(r["edge_arcsec"]) < 70:
                continue
            limit = INVENTORY["effective"](r)
            table.writerow([r["filefracday"][:4], r["filefracday"], r["field"], r["filtercode"],
                            r["ccdid"], r["qid"], r["expid"], r["mjd_mid"], r["ra"], r["dec"],
                            r["seeing"], r["edge_arcsec"], f"{limit:.6f}", f"{10**(0.4*(limit-20)):.8f}",
                            int(float(r["mjd_mid"]) // 14) % 2])
    return out.getvalue()


if __name__ == "__main__":
    path = HERE / "manifest.csv"
    content = manifest()
    if "--check" in sys.argv:
        if path.read_text() != content:
            raise SystemExit("manifest changed")
    else:
        path.write_text(content)
