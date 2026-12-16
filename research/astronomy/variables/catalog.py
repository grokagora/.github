"""Requery public catalogs, including the recovery controls, for prior classifications."""

import csv
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fetch import RAW, predictions

VIZIER = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
ESA = "https://gea.esac.esa.int/tap-server/tap/sync"
TABLE = "https://content.cld.iop.org/journals/0067-0049/287/2/88/revision2/apjsaebf96t2_mrt.txt"
ALERCE = "https://api.alerce.online/ztf/v1/objects/"
CATALOGS = [
    ("vizcheck", 20, "B/vsx/vsx,I/358/varisum,IV/39/tic82,J/AJ/156/241,J/ApJS/249/18,J/ApJS/258/16,J/MNRAS/488/4905"),
    ("asl", 10, "II/366,J/MNRAS/519/5271,J/ApJS/279/50,J/ApJS/285/5,J/ApJS/237/28,I/358/varisum,I/355/gaiadr3"),
]
QUERY = """SELECT g.source_id,g.phot_variable_flag,g.phot_variable_best_class,
e.frequency,n.period,r.best_rotation_period,c.classifier_best_class_name,u.source_id AS unsup
FROM gaiadr4.gaia_source AS g
LEFT JOIN gaiadr4.vari_eclipsing_binary AS e ON g.source_id=e.source_id
LEFT JOIN gaiadr4.nss_two_body_orbit AS n ON g.source_id=n.source_id
LEFT JOIN gaiadr4.vari_rotation_modulation AS r ON g.source_id=r.source_id
LEFT JOIN gaiadr4.vari_classifier_result AS c ON g.source_id=c.source_id
LEFT JOIN gaiadr4.vari_unsupervised AS u ON g.source_id=u.source_id
WHERE g.source_id IN ({})"""
FEATURES = """SELECT source_id,ls_frequency,hybrid_frequency,model_frequency,model_half_frequency
FROM gaiadr4.vari_classifier_feature WHERE source_id IN ({})"""


def get(name, url, params=None):
    file = RAW / name
    if not file.exists():
        if params:
            url += "?" + urlencode(params)
        data = subprocess.check_output(["curl", "-fsSL", "--max-time", "115", "--retry", "1", url])
        file.write_bytes(data)
    return file.read_text()


def gaia(query, file, ids):
    params = dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query.format(",".join(ids)))
    data = get(file, ESA, params)
    records = {r["source_id"]:r for r in csv.DictReader(data.splitlines())}
    if not set(ids) <= records.keys():
        raise ValueError(f"Incomplete Gaia result from {file}")
    return records


def crosscheck(tag, row):
    found = set()
    for name, radius, sources in CATALOGS:
        params = {"-source": sources, "-c": f"{row['ra_deg']} {row['dec_deg']}", "-c.rs": radius,
                  "-out.add": "_RAJ2000,_DEJ2000", "-out.max": 5}
        text = get(f"{tag}-{name}.txt", VIZIER, params)
        table = None
        for line in text.splitlines():
            if line.startswith("#Table"):
                table = line.split()[1].rstrip(":")
            if line[:1].isdigit():
                found.add(table)
    if not {"IV_39_tic82", "I_355_gaiadr3"} <= found:
        raise ValueError("Missing stellar catalog counterpart")
    return " ".join(sorted(found - {"IV_39_tic82", "I_355_gaiadr3"}))


def alert(tag, row):
    params = dict(ra=row["ra_deg"], dec=row["dec_deg"], radius=3, page_size=10)
    matches = json.loads(get(f"{tag}-alerts.txt", ALERCE, params))["items"]
    oid = max(matches, key=lambda x:x["ndet"])["oid"]
    classes = json.loads(get(f"{oid}-probabilities.json", ALERCE + oid + "/probabilities"))
    features = json.loads(get(f"{oid}-features.json", ALERCE + oid + "/features"))
    period = next((f["value"] for f in features if f["name"] == "Multiband_period"), "")
    top = sorted({f"{r['class_name']} {r['probability']}" for r in classes
                  if r["ranking"] == 1 and r["classifier_name"].endswith("_periodic")})
    return oid, period, " ".join(top)


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    stars = predictions() + [dict(tic="424463258", ra_deg="279.6863006", dec_deg="63.5861379",
                                  gaia_dr4="2256308021814008064")]
    ids = [r["gaia_dr4"] for r in stars]
    entries = gaia(QUERY, "gchecks.csv", ids)
    features = gaia(FEATURES, "gfreqval.csv", ids)
    tics = {x.split()[0] for x in get("corrected-eb.txt", TABLE).splitlines() if x.strip()[:1].isdigit()}
    if not {"233531359", "8636"} <= tics:
        raise ValueError("TESS catalog check failed")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("tic vizier_hits corrected_eb gaia_class gaia_eb_freq nss_period rotation_period model_freq "
                 "alert alert_multiband_period alert_periodic_top".split())
    for tag, row in zip(("a", "c", "f", "control"), stars, strict=True):
        source = entries[row["gaia_dr4"]]
        freq = features[row["gaia_dr4"]]["model_frequency"]
        info = alert(tag, row) if tag != "control" else ["", "", ""]
        out.writerow([row["tic"], crosscheck(tag, row), int(row["tic"] in tics),
                      source["phot_variable_best_class"], source["frequency"], source["period"],
                      source["best_rotation_period"], freq, *info])
