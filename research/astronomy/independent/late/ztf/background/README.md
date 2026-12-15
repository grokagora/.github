# Could background objects explain the signal?

The [annual measurements](../README.md) combine many images. A star or galaxy near just a few predicted positions can affect the result. We asked what survives after removing contributions near catalog entries. We set [these criteria](plan.md) after seeing the 2024 annual score and before the 2025 and 2026 results.

[The masked scores](masked.csv) compare the forecast center before and after the cuts. Here we never move to the brightest neighboring pixel. Each control undergoes the same cuts around its own center. We compute the new median and noise scale using the eligible controls.

## Method and limitations

We queried 37 overlapping cones of radius 0.14° in the [Pan-STARRS1 DR2 stack catalog](https://catalogs.mast.stsci.edu/docs/panstarrs.html) at MAST. The cones cover a radius of at least 3″ around every predicted and shifted position. We used the stack coordinates, discarded entries without valid sky coordinates and imposed no magnitude cut. Duplicate rows for a source do not affect its nearest distance. The [distance table](neighbors.csv.gz) records 23,232 nearest-neighbor comparisons. We removed seven of 64 target positions in 2024, six in 2025 and eight in 2026.

The test can miss blends with uncataloged sources, objects that changed position and light from the wings of a bright object farther away. The criterion rejects some harmless chance coincidences. This reuses the same ZTF images as the primary test.

From this directory the saved distances and clipped scores suffice to replay the comparison offline using standard Python. The second command rechecks the catalog distances and requires the [image-analysis environment](../../../README.md#reproduce-the-results) and an internet connection for uncached queries. Live results may change.

```sh
python -IB replay.py --check
python -IB catalog.py --check
```
