# Can the later C024 measurements recover the three earlier positions?

Yes, within 0.32″ under the assumed weights. We omitted all three proposed DECam positions from 2015 and July 2016, then fitted the nine release measurements, two CFHT nightly means and two November 2020 positions. The largest miss was 0.316″ at the July 2016 exposure, mostly in declination.

**This is a retrospective consistency check.** Both new searches used a forecast that included the three early positions. Omitting them from a refit cannot undo that selection. The result does not establish an independent identification or a discovery.

## Angular errors in arcseconds

| Omitted set | Measurements in time order | Earlier forecast | Refit excluding this set |
| --- | --- | --- | --- |
| Early DECam | 497114, 497124, 554309 | 54.004, 54.086, 9.178 | 0.044, 0.084, 0.316 |
| CFHT | 27 July 2014, 2 February 2016 | 0.377, 0.105 | 0.156, 0.055 |
| November 2020 DECam | 953779, 954075 | 0.412, 0.367 | 0.072, 0.101 |

Each refit uses the nine original positions and the other two sets. The first comparison uses the nine originals alone as the earlier forecast. Its short arc leaves substantial uncertainty. The other comparisons use the twelve-position forecast from the original nine plus the three early observations. The [full results](residuals.csv) give predicted minus measured east and north components, radial distances and sensitivity checks.

## Assumptions and replay

[run.py](run.py) uses the [existing planetary model](../../orbit/README.md) with the [C024 seed and weights](../c024/track.py). The [nine original observations](../../followup/c024.csv) retain their individual uncertainties. Each of the [three early positions](../../followup/peaks.csv) keeps its assumed 0.20″ uncertainty per axis. The November pair uses the unshifted [trial](../c024/trials.csv) and [mid-exposure times](../c024/primary.csv).

For CFHT we average the [Gaia-registered centroids](../deep/centroids.csv) and times within each short sequence, using T09 as a nearby observer on the same summit. This gives one weight to each night. We assume 0.20″ per coordinate per CFHT or 2020 night, then repeat with 0.10″ and 0.40″ for both new sets wherever included. All seven held-out positions stay within 0.323″ in those runs. These are sensitivity choices. The fits do not model correlated calibration errors, trailing or uncertainties in source selection.

From this directory, run the following command using locally cached packages. It reads only saved measurements and leaves the input files unchanged.

```sh
uv run --offline --isolated --python 3.12 --with astropy==8.0.3 --with numpy==2.5.5 --with scipy==1.18.1 python -IB run.py --check
```
