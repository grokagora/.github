# Does the C024 signal move between dates?

**A paired-image test favors motion close to the forecast.** In 22 same-filter pairs, the best displacement had 1.00 times the predicted component along the path and −0.05 across it. The nominal score and the best score each beat all 80 comparison paths. A second calculation that matched image sharpness and used photometric calibration picked the same displacement.

These 44 images come from the [earlier 192-frame analysis](../README.md). We knew the annual results when we designed this test. The orbit supplies each pair's midpoint and expected displacement, so this is a targeted motion check. We have no independent identification, and the original 2024–2025 repeat still fails.

![Displacement scan and peak scores for C024 and the comparison paths](displacement.png)

## What changes if we swap the dates?

For each pair, the forecast puts the source at A on the first date and B on the second. We measure both positions in both images. We add the change at A to the opposite change at B. A steady source at either position should largely cancel. A moving source should brighten the first position on the first date and the second on the second date. Reversing the dates reverses the raw score.

We [fixed the rule](protocol.md) before measuring the swapped positions. We selected [22 pairs](pairs.csv) covering 32 UTC dates using exposure metadata. No image appears twice. We allowed one common rotation and scale of the predicted displacements about the fixed midpoints. The search applies to all 81 paths, including the target. A multiplier of (1, 0) means exactly the forecast and (−1, 0) exchanges the dates. We excluded lengths below 0.5. The difference statistic is zero for coincident endpoints by construction. It cannot provide a likelihood ratio against stationary sources.

| Exchange calculation | At forecast | Best score | Best multiplier | Higher or tied comparison peaks |
| --- | ---: | ---: | ---: | ---: |
| [Original normalized filters](tracks.csv) | 4.61 | 5.51 | (1.00, −0.05) | 0/80 |
| [Matched and calibrated](calibrated.csv) | 4.42 | 5.07 | (1.00, −0.05) | 0/80 |

The scores measure contrast against the control median and scaled median absolute deviation at the forecast multiplier. The best grid point lies one step from the forecast. The grid step gives no uncertainty interval. Both approaches reuse the same pixels. Shared sky structure and a search across many correlated positions limit the interpretation of the ranks.

## Does the fitted motion transfer to another year?

We [specified these checks](robustness.md) after seeing the original exchange result. Each path gets its own best multiplier on two years and is evaluated without tuning on the third. The held-out contrast is relative to that year's nominal control scale.

| Year tested | Pairs | Multiplier from the other years | Held-out score | Controls at least as high |
| --- | ---: | ---: | ---: | ---: |
| 2024 | 6 | (1.00, −0.05) | 2.71 | 0/80 |
| 2025 | 5 | (1.00, −0.05) | 0.98 | 11/80 |
| 2026 | 11 | (1.05, −0.05) | 3.14 | 0/80 |

The [2025 check](transfer.csv) is weak again. Dropping every pair touching [one date at a time](dates.csv) left the target ahead of all controls in 29 of 32 nominal and 31 of 32 fitted comparisons. Removing 9 September 2026 left two stronger comparison peaks. In every deletion the fitted along-path multiplier was 1.00 or 1.05 and the perpendicular multiplier was −0.05.

## Image matching and stationary-source checks

In the second measurement we approximate each point-spread function by a circular Gaussian. Convolving with the other exposure's blur makes the two effective widths equal. We apply a common matched filter and broader background filter, use cubic interpolation and the same zero-point, color and magnitude convention as the [earlier injections](../sensitivity/README.md). The [noise table](noise.csv) records the control scale per pair. The two endpoints both contribute positive [combined signals](annual.csv), though the first endpoint in 2025 is negative.

We added artificial sources of r = 22.5 to each control path separately. Leaving the source fixed at either endpoint changed the nominal calibrated contrast by less than 0.03 in all 160 tests. Moving it from A to B raised the contrast by 5.97 to 6.62. The simulation matches the Gaussian and calibration assumptions of the filter. Real seeing asymmetry, astrometric errors, crowding and color differences remain possible biases.

## Reproduction

Run `python3.12 -I check.py` here for a standard-library verification. With the parent study's verified cache and Python environment, run `python run.py --check`, `python robust.py --check` and `python plot.py`. The [target grid](target.csv) is included. The [separate two-way test](../motion/README.md) still needs fresh data.
