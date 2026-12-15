# Frozen Pan-STARRS test

Use the single-epoch PS1 DR2 skycell warps in [the manifest](warps.csv) at the [predicted positions](predictions.csv). All precede the fitted nights. We selected g, r, i and z, omitting y for depth. Forecasts use the catalog MJD as TAI at F51. Allow a small time convention error relative to a 0.6″ smoothing scale. No position from these images enters either fit.

## Primary test

Seek repeated weak signal across nights. Search the same standardized shift along the major axis on all nights, from −3 to +3 formal standard deviations in 0.1 steps. Orient each axis toward increasing RA. This approximation to correlated extrapolation error tests one restricted family of paths. Use a fixed circular Gaussian of 0.6″ dispersion minus a broad 2.4″ background Gaussian. Center and scale by the median and 1.4826 times median absolute deviation of valid filtered pixels. Mask gaps and edges. Use the same frame and shift for the central and comparison tracks. Omit a frame at that shift if the center or fewer than half of the 40 controls have usable coverage.

Clip each standardized pixel score at ±4. Average by UTC night, then average the nights with equal weight. For each of the 40 control tracks translate the predictions perpendicular to the uncertainty axis by ±3″, ±4″, …, ±22″. Repeat the same shift search for each control, omitting unavailable samples. Compare maxima only at shifts retaining at least eight nights and at least half the nights available to that track at its best-covered shift.

Require the central maximum to beat all eligible comparison maxima, at least 30 eligible control tracks and at least three individual nights with mean score above two at that shift. For a passing candidate inspect independent fixed-sky comparison images for the contributing nights and test for motion within nights where possible. Any strong recurring source needs review. Report unequal coverage and selection effects. This screening statistic cannot assign an identification or a calibrated probability. Failure of a faint source to pass is inconclusive.
