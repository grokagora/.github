# C024 northward offsets in 2025

**Both calibrated positions lie northwest of the 16-position forecast. Adding September still leaves October 0.415″ north of its prediction.** We chose this diagnostic after seeing the offsets. It leaves the [primary screen](../protocol.md) and its predictions unchanged.

**October fails the [fixed-source check](../README.md#the-2025-fields).** The older Pan-STARRS images show a nearby source in all three bands. Its light could shift the October centroid. The calculations below describe what would happen if the two peaks belonged to C024. We exclude October from the evidence for a later recovery.

| Date checked | 2025 night added to the fit | East | North | Radial offset | North uncertainty |
| --- | --- | ---: | ---: | ---: | ---: |
| 30 Sep | Neither | −0.218″ | +0.309″ | 0.378″ | 0.339″ |
| 27 Oct | Neither | −0.256″ | +0.546″ | 0.603″ | 0.338″ |
| 27 Oct | 30 Sep | −0.081″ | +0.415″ | 0.423″ | 0.245″ |
| 30 Sep | 27 Oct | −0.033″ | +0.069″ | 0.077″ | 0.244″ |

The table shows measured minus predicted coordinates. October’s original north offset exceeds September’s by 0.237″. The formal uncertainty of that difference is 0.283″. Both forecasts depend on the same orbit, giving their north residuals a modeled correlation of 0.65. The two directions of this check reuse the same data. The last row is a prediction backward in time.

## Sensitivity to the earlier astrometry

The shift is mostly along the better-constrained short axis of each original prediction ellipse. Orienting each short axis northward gives offsets of +0.347″ and +0.587″. The [average across the two nights](joint.csv) is +0.467 ± 0.235″ including the cross-night covariance. This pattern is sensitive to assumptions about shared errors.

- Adding a 0.10″ common error per observatory and UTC date to the original 16 measurements changes the average to +0.396 ± 0.288″. October remains 0.338″ north after fitting September.
- Omitting the three precise T09 positions on the same November 2018 night changes the average to +0.372 ± 0.268″. October remains 0.340″ north after fitting September.
- Changing the assumed uncertainty of each new night from 0.20″ to 0.10″ or 0.40″ leaves October 0.308″ or 0.510″ north after fitting September.

The data show a common direction and weaker evidence for a change between nights. These checks do not isolate an orbital error, shared calibration bias, source confusion or an incorrect association. A single September image and an October pair spanning under two minutes give little information about motion. The initial search near predicted positions and the later choice of these dates preclude interpreting the formal distances as calibrated significance.

## Calculation

We use the [original orbit inputs](../forecast.py) with the planetary model and the [Gaia-calibrated positions](../registration/astrometry.csv). The [nightly means](means.csv) use the same weight for time and both angles within each frame, inversely proportional to the sum of its estimated east and north error variances. September contributes one i frame. October contributes two frames in g and r. The orbital fit assigns one uncertainty per coordinate per night, without treating October’s two frames as independent nights.

The [holdout table](holdouts.csv) gives offsets and formal uncertainties in arcseconds. The covariance combines the orbit Jacobian with independent measurement errors on each new night. The shared-error model adds a common Gaussian shift to each original site and UTC date, independent between dates and between axes. The short axes are fixed before adding either new night within each error model. The two- and four-coordinate distances are Mahalanobis distances. We verify both directions of the full refits against linear covariance conditioning to 0.001″ per coordinate.

From this directory, with the pinned packages cached, run

```sh
uv run --offline --isolated --python 3.12 --with astropy==8.0.3 --with numpy==2.5.5 --with scipy==1.18.1 python -IB run.py --check
```
