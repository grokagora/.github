# Can motion fitted on one set of dates predict a second set?

Freeze this plan and [manifest](manifest.csv) before requesting the remaining Palomar cutouts. The old 2024–2025 annual repeat failed. Its 192 frames play no part here. The earlier trajectory from 16 positions through November 2020 still supplies every stamp center, including the dominant curvature and motion. The test fits *local corrections* to that motion. It cannot discover an orbit blindly.

## Samples

Use all 286 previously unexamined 2021–2023 exposures with the [existing masks, depth and clearance rules](../protocol.md). Split in advance by the parity of the integer part of midpoint MJD divided by 14. The folds have 143 frames each. Repeat the procedure separately on 275 previously unused 2024–2026 frames as a secondary diagnostic regardless of the primary outcome. Those dates may overlap the earlier experiment. Do not combine experiments to rescue a miss.

Use the same 140″ science cutouts, metadata verification, normalized narrow-minus-broad Gaussian filter, bilinear interpolation, clipping at ±4, r-equivalent weights, and 121 sky tracks centered on a 10″ grid as before. Omit invalid frames with a recorded reason. Each measurement must retain at least 85% of planned frames and 85% of planned squared weight in its fold. Divide the weighted sum by the square root of the retained squared weight. For each receiving fold standardize against the median and 1.4826 times median absolute deviation of the unsearched control centers in that fold.

## Forward test

For each track independently, fit a constant offset in east and north, two linear rates, and a scalar correction to the annual parallax. Use the same search for target and controls. In arcseconds the correction at date t is

    (E,N) + (u,v) * (MJD - T)/365.25 + p * P(t)

where T is 59765 for 2021–2023 and 60861 for 2024–2026. P is the negative of the Earth's barycentric position in AU projected on the local east and north axes at the supplied forecast. Thus p is the amplitude correction in arcseconds per AU. Use Astropy's built-in ephemeris. The basis approximates small errors in a trajectory over three years. It is not a dynamical refit.

Start with all five coefficients on the integer grid from −2 to +2. Refine the best point first by half then by quarter steps in all five coordinates using the 3^5 nearest combinations at each step. Stay inside the original bounds. Use the first maximum in lexicographic grid order for ties. A local linear WCS transformation is allowed within each small search region. Record the coefficients and check the winning positions with full WCS.

Fit only on fold 0, then score the fitted track on fold 1 without optimizing anything on fold 1. Reverse the folds. Also report the zero-correction scores. Require the target and at least 110 common controls with both predictions and both center scores. If coverage fails, report inconclusive.

## Decision

Require each held-out target score to reach 3 and exceed all but at most one common control. Require the sum of the two held-out scores divided by √2 to reach 5 and strictly beat every common control. Require the two fitted corrections to agree to within 1.5″ root mean square in two dimensions across the full sample, with equal frame weights. Report all four checks and any coefficient on a boundary. This is a joint predictive test of a local path. Shared sky, the forecast, model search and exchange of fitting and testing roles preclude interpreting the combined contrast as Gaussian significance. Passing would support the predicted motion in new pixels. It would not establish a new body, a catalog identification, or a distance independent of the forecast.
