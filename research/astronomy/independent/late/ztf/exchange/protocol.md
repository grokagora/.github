# Does a source move between the two predicted positions?

This is a retrospective check on the 192 Palomar images already examined. We know the yearly results. Fix the following paired comparison before scoring the swapped positions. The goal is to distinguish a source that changes position from a sky pattern repeated on both nights.

## Pair selection

Take all same-filter image pairs more than half a day but less than nine days apart with a forecast displacement strictly between 6″ and 33″. Use the tangent plane at the midpoint declination. Let w be the original r-equivalent sensitivity weight. Sort descending by H = 1/(1/w₁² + 1/w₂²) and break ties by earlier first and second exposure IDs. Greedily retain a pair if both frames are unused. Use the original forecast with no offset. Separate years automatically have disjoint pairs. No substitution.

## Exchange

Write d for the east and north displacement and c for the midpoint. For each multiplier (a,b), rotate and scale d to v = (a d₁ − b d₂, b d₁ + a d₂). Evaluate the two sky positions A = c − v/2 and B = c + v/2 on *both* images, with the original WCS and normalized, clipped filters. For every path sum

    H × [(s₁(A) − s₁(B))/w₁ + (s₂(B) − s₂(A))/w₂]

and divide by √(2 ΣH). This approximately cancels a steady signal at either position if its response scales with w. Seeing, calibration, clipping and foreground structure limit cancellation. Swapping the dates exactly reverses the sign. Coincident endpoints yield zero by construction.

Use the 9 by 9 grid of sky displacements at 5″ spacing from −20″ to 20″ on each axis, including the target at zero. Try all (a,b) on a 0.05 grid with 0.5 ≤ length ≤ 1.2. Include (1,0) for the predicted direction and scale. Require at least 85% of pairs and H at a multiplier, and 95% of multipliers including (1,0) per track. Require the target and at least 72 eligible controls or report inconclusive. Use the median and 1.4826 times median absolute deviation of nominal control scores to standardize all scores. Report annual nominal signs using the raw exchange statistic.

## Decision

Require a nominal target contrast ≥3, ahead of all eligible nominal controls, and positive raw signs in at least two years. Additionally the highest scanned target contrast must beat every scanned control peak and the fitted multiplier must be within 0.20 of (1,0) in Euclidean distance. Report both tests. This uses the predicted midpoints and the shape of the predicted displacements. It cannot determine an orbit independently or replace the failed 2024–2025 repeat. The scores are empirical contrasts, not Gaussian significances.
