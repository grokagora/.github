# Could Earth’s receiving stations explain the annual pattern?

**A February increase survives a direct reading of the original telemetry tapes.** With large jumps excluded, the fitted February fluctuation is 10.3% higher than August. Taking just the best-covered tracking ID each night and comparing within those IDs leaves 8.6%. This weighs against a seasonal change of tracking stations as the sole explanation. It cannot distinguish vibration at Hadley from instrument noise.

[Back to the 76 nights](README.md) · [Receiver records](receivers.csv) · [Results by ID and coverage](receiver_scores.csv)

## Read the signal before the archive merges the records

The Moon transmitted the same digital samples to Earth regardless of which station was listening. The archive and the original tapes can share those samples. Decoding the [PSE tapes](https://darts.isas.jaxa.jp/missions/apollo/format/PSE_Tape_Format.html) and [work tapes](https://darts.isas.jaxa.jp/missions/apollo/format/Work_N_Format.html) separately lets us keep the receiving station code and use a different division into blocks.

| Apollo 15 at lunar midnight | Nights | February correlation | Fitted February vs August |
| --- | ---: | ---: | ---: |
| Complete scans | 76 | +.583 | +15.6% |
| Reject scans with a jump over eight counts | 76 | +.517 | +10.3% |
| Use only the ID with most retained scans | 76 | +.474 | +9.8% |
| Same selection, subtract each ID’s mean from both variables | 76 | +.432 | +8.6% |
| Same adjustment, require at least 120 retained scans per selected ID | 72 | +.553 | +10.8% |

For each ID separately, require at least three dates. The number with a positive correlation is 14 of 16 at a 30-scan minimum per date, 15 of 15 at 60 and 10 of 12 at 120. Some have only three observations. Several can cover the same night. These are exploratory sensitivity checks with repeated dates. The [four-bit IDs](https://darts.isas.jaxa.jp/missions/apollo/data_correction.html) are reported in decimal. The documentation does not map every observed code to a named dish.

## Move the window across the lunar night

One concern is that the Moon’s position in Earth’s sky also varies seasonally when we always observe at lunar midnight. Shift each observation four Earth days earlier or later. This changes where the Moon appears in the sky while leaving the calendar nearly unchanged. A simple dependence on how far south the Moon appears should move along with that geometry.

| Offset | Matched nights | February correlation | Correlation with southern declination | Fitted fluctuation peak | Fitted southernmost date |
| --- | ---: | ---: | ---: | --- | --- |
| Four days earlier | 55 | +.719 | +.674 | Late January | Early February |
| Midnight | 55 | +.723 | +.483 | Late January | Mid-December |
| Four days later | 55 | +.575 | −.263 | Late February | Late October |

The fitted annual peak of southern declination moves about 99 days earlier. The fluctuation peak moves about 23 days later, with little movement in the earlier years and a larger shift in the later years. The February correlation stays positive at all three offsets in both intervals. Using six-hour windows instead gives +.554, +.431 and +.277 across 50 matched nights. The [full scores](sky_scores.csv) also show the changing correlations with Earth–Moon distance, the direction of Earth as seen from the Moon, subsolar latitude and solar flux. Several change sign or strength across offsets and years. No single driver is established.

## Methods and replay

[Direct tape analysis](receivers.py) uses the [gain audit’s files](gain.md#reproduction), the same six-hour windows and the original February cosine. Require normal-rate synchronized frames, hardware timestamps, clear PSE error flags, WTN package 2 and a consistent identification pattern of 10011. Keep an entire cycle of 90 consecutive frames at one ID, frame 1 through 89 then 0, with 590–620 ms between frames. Each cycle spans about 54 seconds. Each frame has 28 recorded short-period samples and 24 valid adjacent differences. Compute RMS over the 2,160 differences and omit constant cycles. Start times within one second of another complete scan are excluded from the pooled analysis to limit double counting during handovers. At least 128 scans survive per pooled night after jump filtering. Use the log of the median scan RMS. The contrast is 100 × (exp(2 × slope) − 1). The adjusted slope uses the residuals after removing mean levels by tracking ID.

[Sky comparison](sky.py) uses existing [half-hour summaries](night.py) from April 1972 on. Subtract the median log reading for the corresponding solar hour bin learned from 1972–74. Exclude eclipse dates and adjacent UTC dates. Use windows of 24 or six hours centered on each offset. Require at least half the possible complete half-hours in all three windows and take the median residual in each. Record the [matched observations](sky.csv) and geometric quantities at the window center from DE440. Southern declination uses the negative sine of geocentric declination. Subtract the mean of each variable for each offset and calendar year, using the year of lunar midnight. For fitted peaks apply the same centering to annual sine and cosine terms and fit both. Day zero is January 1 and negative days fall in the preceding year. These computations use the same observation periods that motivated the search.

After the [gain replay](gain.md#reproduction) and [original archive replay](README.md#reproduce), run from this directory. Pass `--cache DIR` to the first script if using a single telemetry directory.

```sh
uv run --python 3.12 --with numpy==2.5.5 python -B receivers.py --check
uv run --python 3.12 --with numpy==2.5.5 --with scipy==1.18.1 --with spiceypy==8.4.0 python -B sky.py --check
```
