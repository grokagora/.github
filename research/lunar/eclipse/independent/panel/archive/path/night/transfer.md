# Does the February rise follow the clock or the station?

**At Apollo 15 the short-period seismometer varied more around February.** At the very same hours on the Moon, Apollo 16 tended to vary less. On 54 dates with coverage at all three stations, the fitted February increase over August at Apollo 15 was 11.5%. The ratio of Apollo 15 to Apollo 16 readings increased by 21.0%. The contrast shrinks when we compare the sites at their own midnights.

![Fitted February changes for each site and the ratio of Apollo 15 to 16, with ranges after omitting one calendar year at a time](contrast.svg)

We [specified the comparison](transfer-test.md) before retrieving the recordings on either side of the other sites’ earlier measurements. We already knew their general seasonal patterns. Each row below uses the same 54 lunar nights. We measured the typical change between adjacent digital readings in six-hour windows at three offsets relative to midnight at Apollo 15.

| Center | Apollo 14 | Apollo 15 | Apollo 16 | Apollo 15 relative to both other sites |
| --- | ---: | ---: | ---: | ---: |
| 24 hours earlier | +0.7% | +6.7% | −8.8% | +11.3% |
| Midnight | +3.3% | +11.5% | −7.8% | +14.3% |
| 24 hours later | +3.2% | +5.3% | −11.5% | +10.2% |

The final column divides Apollo 15 by the geometric mean of the other two. It remains positive at all three offsets after fitting a linear drift and on 27 dates from 1975 onward. The direct Apollo 15 to 16 comparison and year omissions are extra checks. Omitting one calendar year at a time gives +18.1% to +26.4% for the direct ratio at midnight. These ranges show sensitivity to particular years. They have no confidence level. [All fits, including the 10th and 90th percentiles](transfer_calendar.csv)

## Two ways of moving the clock

* At [each site's own midnight](local_clock.md), the ratio of Apollo 15 to 16 increases by 15.7% in 27 matched 24-hour windows and 11.1% in 16 matched six-hour windows. Apollo 16 by itself changes by just +0.1% in the latter comparison. Its direction is sensitive to timing and coverage.
* At [a fixed time after sunset](twilight.md), the February rise at Apollo 15 is 8.9–10.7% across three estimates of the skyline on 42 nights. The shorter time in darkness around February explains about 0.35% under a smooth decline model. The actual terrain, heat flow and sensor response are more complicated.

These tests use overlapping years and the same underlying telemetry. Neither points to a single process operating everywhere on the Moon. The [other vertical channel at Apollo 15](axes.md) failed its original test. We have evidence for a recurring change in the recorded signal. Its physical origin remains unresolved.

## Can ten minutes stand in for six hours?

We tested the [same two schedules](sampling.md) on new Apollo 14 and 16 recordings a day before and after the Apollo 15 midnight dates. Both schedules use 60 ten-second blocks. One takes ten consecutive minutes. The other takes ten seconds every six minutes. We predicted that the distributed schedule would estimate the six-hour median more accurately in at least two thirds of qualifying windows at each site and offset.

| Site | Day before | Day after | Individual comparisons won |
| --- | ---: | ---: | ---: |
| Apollo 14 | 71/71 | 70/70 | 4,011/4,897 |
| Apollo 16 | 66/66 | 66/67 | 3,592/4,646 |

**273 of 274 windows** favored spreading the observations when comparing median errors across paired start positions. An individual version won 79.7% of the comparisons. The win rate fell to 55.2% against 60 randomly selected blocks and 50.3% against one randomly placed block per six minutes. The evidence favors covering more of the night. Exact regular spacing makes little difference. [Window scores](transfer_scores.csv) · [Single versions and controls](transfer_trials.csv)

## Replay

The [script](transfer.py) uses the [same raw XA recordings](controls.md) with additional windows downloaded through [EarthScope](https://service.iris.edu/fdsnws/dataselect/1/). [Window statistics and SHA-256 digests](transfer.csv) include empty returns and failures of the coverage cut. A ten-second block needs 390 valid adjacent pairs and a largest absolute step of 1–8 counts. Use its root mean square step. Require 1,080 usable blocks per six hours, and 30 per sampled version. For the calendar comparison require all nine station and offset combinations. At measurement time use a cosine with period 365.2422 days peaking February 1, 1972. Fit log response to an intercept and that cosine. A coefficient b gives 100 × (exp(2b) − 1) percent. Fits with linear drift are separate.

```sh
uv run --python 3.12 --with numpy==2.5.5 --with obspy==1.5.2 python -B transfer.py --check
python3.12 -IBS contrast.py
```
