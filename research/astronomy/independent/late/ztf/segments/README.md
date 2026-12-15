# Does the C024 signal repeat on different sky?

We knew the full 2024 contrast of 8.307 when we set up this retrospective check. Commit `e8667b1` fixed the [rules](protocol.md) and [frame assignments](groups.csv) before measuring the halves. This reuses the [annual test](../protocol.md) and its [forecasts](../forecast.csv). It cannot change any annual outcome.

Within each year we split at the UTC date boundary nearest half the planned sum of squared weights. We then removed both dates wherever forecasts in distinct groups approached within 210″, including across years. This removed 22 dates and 41 frames. The closest two retained forecast centers from different groups are 240.57″ apart. Even the combined half-diagonals of two nominal 140″ squares span only 198″.

Each group uses one common offset across all its frames. We compare the central contrast to the centers of the shifted tracks, then compare the largest contrast in a 1.5″ disk to the maximum in each control disk. Positive groups require at most 5% of centers tying or exceeding the target, a peak ≥ 5 / √2 and no control peak as high. Both groups must be positive with offsets within 1.0″ for a repeat. These are descriptive thresholds. The contrasts have no calibrated conversion to significance.

## Results

**Only 2024 repeats under the split rule.** All six groups have 120 eligible controls. The [group summaries](summary.csv) and [all tracks](tracks.csv) give more precise values. The two counts in each row are the numbers of controls tying or exceeding the target at the center and after searching. Weight retained is the fraction of that group's original squared weight after removing overlaps.

| Group | Frames / UTC dates | Weight retained | Center | Peak | Counts | Offset east, north in ″ | Result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 2024 early | 31 / 21 | 100% | 6.352 | 6.704 | 0 / 0 | −0.25, +0.25 | Positive |
| 2024 late | 28 / 19 | 85.6% | 4.881 | 5.043 | 0 / 0 | 0, +0.25 | Positive |
| 2025 early | 30 / 21 | 92.6% | −0.635 | 0.462 | 84 / 90 | +1.50, 0 | Failed |
| 2025 late | 28 / 20 | 87.2% | 3.731 | 3.731 | 0 / 0 | 0, 0 | Positive |
| 2026 early | 14 / 13 | 32.4% | 4.524 | 4.543 | 0 / 2 | 0, +0.25 | Failed |
| 2026 late | 20 / 11 | 63.1% | 3.255 | 3.301 | 0 / 6 | −0.25, 0 | Failed |

The early 2025 maximum sits on the search boundary and trails most controls. Both 2026 groups rank first at their exact forecast centers but lose to controls when each track can choose its best offset. The late 2026 peak also falls below the threshold. Removing nearby patches reduced the available weight most in 2026.

The [paired comparisons](pairs.csv) use the difference between squared-weight mean forecasts, then add the change in best offset. The time column gives the interval between weighted mean dates. The nearest column gives the smallest distance between any two forecast centers in opposite halves of that year.

| Year | Days | Nearest in ″ | Forecast east, north in ″ | Adjusted east, north in ″ | Offset gap in ″ | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2024 | 88.16 | 681.92 | −1245.91, −562.81 | −1245.66, −562.81 | 0.250 | Repeated |
| 2025 | 101.43 | 443.06 | −892.08, −490.11 | −893.58, −490.11 | 1.500 | Failed |
| 2026 | 97.06 | 315.52 | +2665.15, +252.74 | +2664.90, +252.49 | 0.354 | Failed |

The forecast averages shift southwest in 2024 and 2025 and northeast in 2026. A search restricted to 1.5″ forces the adjusted displacement to follow nearly the same direction. The useful check is whether the signal stands out in both fields at consistent small offsets. A single fixed sky patch cannot account for both separated 2024 stacks, but unrelated foregrounds and common instrumental effects remain possible. This test cannot measure single-night motion, identify the object or establish a new orbit.

## Reproduction

Run in this directory. The first two commands use only the standard library. The second reconstructs nominal contrasts from the [annual frame contributions](../contributions.csv.gz), then checks the ranks, geometry and decisions. Repeating the peak searches needs the [annual cutout cache](../README.md) and uses the same [pixel processing](../measure.py).

```sh
python3.12 -IB split.py --check > /dev/null
python3.12 -IB check.py
uv run --isolated --python 3.12 --with astropy==8.0.3 --with numpy==2.5.5 --with scipy==1.18.1 python -IB measure.py --check
```
