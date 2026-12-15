# Recovery of artificial sources in the ZTF images

At an assumed **r magnitude of 23.0**, the annual test recovered 14 of 16 simulated sources in 2024, only one in 2025 and 15 in 2026. A source at that brightness could easily fail the 2025 test. At r = 22.5, at least 15 of 16 passed each year.

These are simulations on real image backgrounds. This diagnostic never scored C024 itself. It gives no measurement of the object's brightness.

| Injected PS1 r magnitude | 2024 passes | 2025 passes | 2026 passes |
| --- | ---: | ---: | ---: |
| No addition | 0/16 | 0/16 | 0/16 |
| 21.5 | 16/16 | 16/16 | 16/16 |
| 22.0 | 16/16 | 16/16 | 16/16 |
| 22.5 | 16/16 | 15/16 | 16/16 |
| 23.0 | 14/16 | 1/16 | 15/16 |
| 23.5 | 3/16 | 0/16 | 10/16 |

The [plan](plan.md) was locked in commit `57b71b1`. We tested 16 paths displaced from the forecast, with every sampled position more than 21″ away. The path centers are at least 28″ apart. We used one artificial source at a time in each original science cutout, assuming g−r = 0.7 and r−i = 0.2. We converted PS1 magnitudes to image counts using the [ZTF image calibration equation](https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_pipelines_deliverables.pdf#page=74). We used the original forecast seeing and each frame's pixel scale for both the added Gaussian and the measurement filter.

All 192 frames had usable [photometric calibration](calibration.csv), with 64 per year. We verified each image against the original pixel hash, retained the original normalization and weights, and applied the [same search and coverage rules](../protocol.md). Each year had 120 eligible original control tracks. Their maximum scores of 4.212, 2.754 and 3.405 were below the required score of 5. All 16 injected paths were eligible at every level. The [annual counts](counts.csv) and [individual trials](trials.csv) include a blank check on each path. Peak offsets in the trials are measured in arcseconds from each simulated source's position.

These fractions apply to the selected paths. The injected source follows the nominal trajectory exactly, has constant colors and brightness, and lacks added photon noise, trailing and realistic changes in profile. The same locations recur across brightness levels. The experiment cannot establish a formal limiting magnitude, completeness curve or false-alarm probability.

## Reproduction

Use the original ZTF measurement environment, the cached science cutouts and the parent directory's `frames.csv`, `summary.csv` and `tracks.csv`. From this directory run `python3.12 -IB run.py --check` to repeat the injections and compare all three tables offline. Omitting `--check` rewrites them. A year with insufficient coverage is marked inconclusive with blank pass counts and fractions.
