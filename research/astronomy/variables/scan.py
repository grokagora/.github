"""Reconstruct the exploratory ZTF sample from IRSA's DR24 HATS collections."""

from pathlib import Path
import gzip

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.fs as fs
import pyarrow.parquet as pq
from astropy import units as u
from astropy_healpix import HEALPix


HERE = Path(__file__).resolve().parent
RAW = HERE / ".raw"
BUCKET = "ipac-irsa-ztf/ztf/enhanced/dr24"
COLUMNS = "oid ra dec field filtercode ngoodobs medianmag medianabsdev medmagerr magrms skewness".split()
STARS = {826213100005356, 826214200011386, 848205400006414,
         827216100007365, 849204300008141, 849208300005554}
COLORS = {826114200001813, 849104300005262, 826314200004773, 849304300009865,
          848305400017501, 849108300003336}


def remote(store, name, order, pixel):
    base = f"{BUCKET}/{name}/hats/ztf_dr24_{name}-hats/dataset"
    key = f"{base}/Norder={order}/Dir=0/Npix={pixel}/part0.snappy.parquet"
    return pq.ParquetFile(key, filesystem=store)


def select(store):
    path = RAW / "tb.parquet"
    if not path.exists():
        tile = remote(store, "objects", 4, 1002)
        pq.write_table(tile.read(columns=COLUMNS), path)
    tile = pq.read_table(path, columns=COLUMNS)
    x = {name: tile[name].to_numpy() for name in COLUMNS}
    use = ((x["filtercode"] == "zr") & (x["ngoodobs"] >= 250)
           & (x["medianmag"] > 13.8) & (x["medianmag"] < 17.8)
           & (x["magrms"] > .024) & (x["medianabsdev"] < .045) & (x["skewness"] > 2))
    print(len(tile), "objects", use.sum(), "selected")
    return tile.filter(use).sort_by([("oid", "ascending")])


def download(store, selected):
    grid = HEALPix(nside=32, order="nested")
    cells = grid.lonlat_to_healpix(selected["ra"].to_numpy() * u.deg, selected["dec"].to_numpy() * u.deg)
    for pixel in np.unique(cells):
        path = RAW / f"lc-{pixel}.parquet"
        if path.exists():
            continue
        ids = selected["oid"].filter(cells == pixel)
        file = remote(store, "lc", 5, pixel)
        groups = []
        columns = ["objectid", "lightcurve.hmjd", "lightcurve.mag", "lightcurve.catflags"]
        for index in range(file.num_row_groups):
            data = file.read_row_group(index, columns=columns)
            groups.append(data.filter(pc.is_in(data["objectid"], value_set=ids)))
            del data
        pq.write_table(pa.concat_tables(groups), path)


def other_bands(store):
    columns = ["objectid", "lightcurve.hmjd", "lightcurve.mag", "lightcurve.catflags"]
    # Extra g and i observations of the two follow-up stars, after the TESS test.
    for cell, group in ((4011, 3), (4010, 1)):
        path = RAW / f"color-{cell}-{group}.parquet"
        if path.exists():
            continue
        file = remote(store, "lc", 5, cell)
        data = file.read_row_group(group, columns=columns)
        match = pc.is_in(data["objectid"], value_set=pa.array(sorted(COLORS)))
        pq.write_table(data.filter(match), path)


def lightcurves(prefix="lc"):
    for path in sorted(RAW.glob(f"{prefix}-*.parquet")):
        data = pq.read_table(path)
        for row in data.to_pylist():
            lc = row["lightcurve"]
            t, mag, flags = [np.array(lc[k]) for k in ("hmjd", "mag", "catflags")]
            keep = (flags == 0) & np.isfinite(mag)
            yield row["objectid"], t[keep], mag[keep]


def extract():
    table = ["oid,hmjd,mag"]
    for oid, t, mag in lightcurves():
        if oid in STARS:
            table.extend(f"{oid},{day},{value}" for day, value in zip(t, mag, strict=True))
    for oid, t, mag in lightcurves("color"):
        if oid in COLORS:
            table.extend(f"{oid},{day},{value}" for day, value in zip(t, mag, strict=True))
    text = ("\n".join(table) + "\n").encode()
    return text


if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    s3 = fs.S3FileSystem(anonymous=True, region="us-east-1")
    selected = select(s3)
    download(s3, selected)
    other_bands(s3)
    if set(selected["oid"].to_pylist()) != {oid for oid, _, _ in lightcurves()}:
        raise ValueError("Missing selected objects")
    if extract() != gzip.decompress((HERE / "ztf.csv.gz").read_bytes()):
        raise ValueError("ZTF input changed")
