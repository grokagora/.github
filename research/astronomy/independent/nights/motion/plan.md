# Secondary C024 motion test

Use the locked 16-point forecast and five UTC nights with at least two retained frames, totaling 15 of 27 exposures. Do not select frames by measured brightness or update any prediction from this diagnostic.

| UTC date | Frames | Baseline in minutes | Expected displacement, approximately |
| --- | ---: | ---: | ---: |
| 2018-10-12 | 2 | 60.26 | 2.98″ |
| 2023-11-03 | 2 | 1.98 | 0.11″ |
| 2024-07-14 | 4 | 32.98 | 1.56″ |
| 2024-07-16 | 5 | 49.26 | 2.24″ |
| 2025-10-27 | 2 | 1.97 | 0.10″ |

These approximate displacements use [inventory metadata](../../c024/coverage.csv) before the new forecast. For each night compute the actual forecast displacement from first to last midpoint. Center a common tangent plane halfway between those positions. Fit a straight line to unsmoothed calibrated pixel values using each frame’s WCS. Allow both position and velocity to vary freely. Compare against a stationary source at its own best position. No color or brightness prior applies. Use the same 35 × 35 pixel patch centered at the nightly origin for both fits, with a circular Gaussian of header FWHM, independent nonnegative flux and constant sky per frame. Estimate pixel noise by 1.4826 times the median absolute deviation in the patch. Omit a trial if any frame lacks a complete valid patch.

Initialize the stationary solution at the origin and at the two predicted endpoints. Start free fits from the best stationary solution with zero motion and from the origin with predicted and reversed displacement. Keep the lowest squared residuals in each model. Report fitted displacement, deviation from forecast, midpoint offset, endpoint contrasts and improvement in noise-weighted squared residuals over a fixed source. Repeat around 80 comparison positions on a 9 by 9 grid spaced 10″ apart in east and north. Controls use the same predicted motion and optimizations.

For descriptive counts flag trials with forecast displacement ≥1″, fitted midpoint within 1.2″, endpoint displacement error ≤0.6″, fitted amplitude at least three model noise units in each endpoint, and improvement ≥9. Compare with controls passing these criteria. Exclude short pairs from this count regardless of score. Their small displacement renders a free velocity poorly constrained. Two frames cannot test track curvature or assess whether a single unusual pixel or a blend drives a centroid. These are exploratory checks. The model omits correlated noise, imperfect seeing profiles and residual inter-frame registration errors. No null probability or discovery claim follows from the count.
