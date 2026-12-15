# C024 in public ZTF images

Freeze this plan, the [inventory](inventory.csv), [three forecasts](forecast.csv), [short windows](windows.csv) and [selection code](run.py) before requesting target pixels or detections. Access checks so far used only the documentation's unrelated example. The forecast uses the original [16-position solution](../../nights/forecast.py), I41, and exposure midpoints. We already know that later DECam positions tend north. Do not shift the forecasts to those measurements or refit any orbit here.

## Selection

Use the 64 highest expected r-equivalent sensitivity public science quadrants per calendar year for 2024 and 2025 separately. Evaluate the same test on the 2026 replication set regardless of either outcome. No substitutions. Use zero image information flags, positive seeing and depth, and ≥70″ to the nearest projected quadrant boundary. Assume g−r = 0.7 and r−i = 0.2 for sensitivity ranking and weights. These are illustrative colors. Use the same weights throughout.

## Measurement

Request 140″ square science cutouts. Verify the exposure, detector, filter and midpoint to 2 s. Omit failed downloads, mismatched data or invalid WCS/noise estimates. Use the image WCS to project positions. Convolve with two circular Gaussians of sigma equal to seeing/2.355 and four times that, subtract the broader and normalize by subtracting the median and dividing by 1.4826 times the median absolute deviation. Use the central 120″ square for normalization. Require finite values and at least 95% valid kernel weight in both filters. Use bilinear interpolation and clip each frame’s score to ±4 to limit contamination.

Evaluate the forecast and 120 controls on an 11 by 11 grid of displacements spaced 10″ apart east and north. Search a single common sky offset per track per year on a 0.25″ grid within 1.5″ of its center. For each offset use the sum of clipped scores times weights divided by the square root of the sum of squared weights. Set each weight to 10 raised to 0.4 times the difference between r-equivalent limiting magnitude and 20. This gives inverse-variance flux weighting for standardized scores with independent sky noise. Require at least 52 of 64 images and 80% of the planned squared weight at every accepted offset. Require at least 90% offset coverage for each track and at least 100 valid control tracks. Record omitted frames.

Using the unsearched center scores of eligible controls, subtract the median and divide by 1.4826 times the median absolute deviation. Apply the same rescaling to every target and control score in that year. Use the largest rescaled score in each search disk. Report all ties and higher control peaks. Save each exposure's contribution at the nominal and selected positions for every track. Report the lowest target score when dropping one UTC date at a time at the selected offset, retaining the original control scale. Also test a deliberately wrong track at the nominal center shifted by 10″ east on even integer MJD dates and 10″ west on odd dates. These are diagnostics only.

## Outcome

A year passes if the valid target peak is ≥5 and strictly exceeds every eligible control peak. Require passes in both 2024 and 2025 and a distance ≤1.0″ between their selected offset vectors for two-year support. Report 2026 separately with the identical single-year rule. Call it a replication only if two-year support holds and the passing 2026 offset is within 1.0″ of the average of the two previous offsets. A failed coverage requirement is inconclusive. The scores are empirical contrasts. Shared foreground structure, repeated sky regions, orbit uncertainty and search trials prevent interpreting them as Gaussian significances or identification probabilities.
