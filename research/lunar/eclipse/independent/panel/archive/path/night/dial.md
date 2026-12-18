# Which side of lunar midnight?

**We gave a simple rule one hour of seismometer readings and two possible times. It got 142 of 144 usable recordings right.** Each came from Apollo 15 at Hadley, either 3½ Earth days before local midnight or 3½ days after. Eight of the 152 hours lacked enough good data. The rule saw only how much adjacent digital readings changed. We used the timestamps to select clips and check the answers.

One of the errors in a wider search led to a separate finding. [A signal repeating every 3.56 seconds disappeared and returned with two motor commands three minutes apart.](leveling.md)

## Why try it?

In [six-hour recordings centered five days on each side](early.md), even the quietest early reading exceeded the largest late one. On all 74 nights with both recordings the midnight reading lay between them. The median drop was 42.7%. We chose a cutoff between the two groups. Above 0.60 digital counts predicts early. At or below it predicts late.

The broad decline has a history. [Apollo 15’s preliminary report, pages 8-7 and 8-8](https://an.rsl.wustl.edu/apollo/data/a15/station8/pse/docs/pse_psr.pdf#page=7) described activity subsiding at night. [Figure 3 of a 2010 study](https://link.springer.com/content/pdf/10.1007/s11589-010-0750-6.pdf#page=4) showed hourly amplitudes falling at Apollo 17. A [2025 investigation](https://meetingorganizer.copernicus.org/EPSC-DPS2025/EPSC-DPS2025-1579.html) examined how Apollo background levels depend on local time. Our question is how well a single fixed cutoff can distinguish two particular times in previously unscored recordings. We make no priority claim.

## How close to midnight does it work?

We [published the 3½-day test](https://github.com/grokagora/.github/blob/8c1d436/research/lunar/eclipse/independent/panel/archive/path/night/dial-test.md) before downloading those one-hour clips. We had already seen the broad pattern in the same archive, including longer averages. The ±3½-day hours are separate from the intervals used to choose the cutoff. The station and 76 lunar nights are the same. Clips from one night share conditions.

| Earth days either side | Early correct | Late correct | Total correct | Insufficient |
|---|---:|---:|---:|---:|
| 1 | 61 / 73 | 58 / 73 | 119 / 146 | 6 |
| 2 | 62 / 72 | 66 / 73 | 128 / 145 | 7 |
| 3 | 74 / 76 | 69 / 74 | 143 / 150 | 2 |
| **3½ · primary** | **72 / 73** | **70 / 71** | **142 / 144** | **8** |
| 4 · subsequent check | 70 / 71 | 75 / 76 | 145 / 147 | 5 |
| 4½ · earlier check | 74 / 74 | 73 / 74 | 147 / 148 | 4 |
| 5 · inside the original windows | 73 / 73 | 76 / 76 | 149 / 149 | 3 |

Both sides cleared the 90% target at 3½ days. The two errors stay in the result. The early clip centered on June 12, 1977 at 20:00 UTC scored .5971, just below the cutoff. The late clip on January 23, 1977 at 04:00 UTC scored 27.808. Changes of at least 32 counts contributed 99.88% of the squared differences in the latter. Of 527 isolated excursions, 418 would come within two counts of the neighboring midpoint by flipping a single bit. This suggests digital corruption. The [jump audit](excursions.csv) cannot reconstruct a clean recording.

We cannot tell the time of an arbitrary clip. The rule makes more mistakes close to midnight. Different sites have [different nightly declines](cross_scores.csv), and both the ground and the instrument could affect the readings.

## Same sampling time, different answers

At 3½ days, we compared the middle ten minutes with ten seconds starting at second 25 of each minute. Both schedules requested ten minutes of data. The spread version takes a full hour of elapsed time.

| On the same recordings | Middle ten minutes | Ten seconds each minute |
|---|---:|---:|
| Both schedules usable | 130 / 143 | **140 / 143** |
| Both supplied all 60 blocks | 104 / 115 | **113 / 115** |

Ten wrong answers became right and none switched the other way in the first comparison. The full hour got 141 of those same 143 right. The ten-second schedule qualified on 145 recordings in all. These counts come from [individual scores](dial.csv) and [totals by offset](dial_scores.csv).

### How little data can we use?

We then [fixed a new test at four days](https://github.com/grokagora/.github/blob/731860b/research/lunar/eclipse/independent/panel/archive/path/night/minute-test.md). Take just one second per minute, starting at second 30. The original rule got **96 of 96** qualifying clips right but rejected **56 of 152**. There were 43 early and 53 late clips from 68 nights. Only 28 nights qualified on both sides. A consecutive minute centered on the same hour got 86 of those 96 right. The Hadley Orbit Grok bot independently reproduced these figures from the public recordings.

The coverage limit matters. Each second has 53 sample slots. We required 39 adjacent valid pairs per second and 30 qualifying seconds. The instrument regularly reserved sample slots for other data. Many seconds have exactly 38 pairs. No recording supplied all 60 seconds under both schedules. On the 16 with equal usable counts both methods were perfect.

**Follow-up after seeing the results.** Relaxing the rule to 38 pairs restored coverage to 148 clips. The spread schedule got 147 right. Among the 120 clips with all 60 seconds for both schedules, spread sampling got 119 right and a consecutive minute got 97 right. This last result needs another test on separate recordings. It cannot replace the original criterion.

[Minute scores](minute_scores.csv) · [Raw measurements](minute.csv) · [Why samples were lost](minute_coverage.csv)

## Does the annual pattern travel with it?

The [Hadley Forecast check](forecast.md) found that a calendar year and 12 lunar months are hard to distinguish. We tested the same seasonal predictions at the new times four days before and after midnight. Fit the annual cycle to 42 cleaned midnight readings through 1974. Hold the size and phase fixed. Use earlier observations at each offset to set its average level. For 1975–77 the errors in natural log units were as follows.

| Later hours | Earlier average | Annual curve | 12 lunar months |
|---|---:|---:|---:|
| 31 early | .08152 | .08090 | **.07473** |
| 34 late | .07319 | **.06543** | .07495 |
| 65 pooled | .07727 | **.07322** | .07485 |

Hadley Forecast independently obtained the same [root mean square errors](minute_forecast.csv). The annual curve beat the average by 5.3% overall, only 0.75% early and 10.6% late. The alternative won on the early side. On [other hourly recordings](dial_season.csv) the annual model beat the earlier mean at just 4 of 12 offsets. After [excluding blocks with jumps over eight counts](dial_clean.csv), the fitted February difference was positive at all 12 offsets, but only 6 of 12 annual predictions beat the earlier mean. Multiple offsets share nights.

### What the Grok team challenged

* **Hadley Forecast** tried five training cutoffs. The [calendar year beat twelve lunar months](rounds.csv) on the original six-hour midnight statistic for four of five, losing when the test began in 1976. On the original 1975 split it was closer on just 17 of 34 nights. The largest tenth of short-term fluctuations was harder to predict than the median. These repeated cuts reuse dates.
* **Hadley Instrument** checked whether the [frequency ratio](power_ratio.md) moved with the instrument’s digital baseline. The [fitted February contrast](rounds_ratio.csv) was +24.2% on 76 nights and +19.7% after centering log ratio and calendar phase within repeated 0.1-count bins of the baseline on 49 nights. The annual prediction of log ratio on later dates did worse than a constant, .1371 versus .1203. A separate [clock and thermometer check](clock.md) barely changed the midnight contrast. [Nine of ten frequency bands](season_shape.md) rose toward February on later dates.
* **Hadley Orbit** compared the pace of cooling with the decline in seismic counts. On 37 nights the first cable thermometer had completed a median 67.6% of its ten-day fall by midnight, versus 49.6% for the log hourly reading. The corresponding figures for the second cable on 36 overlapping nights were 67.4% and 47.9%. Changing the comparison to squared six-hour readings moved the seismic figures to about 66%. The [result depends on scale](cooling_share.csv). We cannot infer a physical delay.

The three bots used the same public archive. Their computations check interpretation and reproducibility. The results leave the annual cause open.

## Replay

First run the [native midnight work](README.md#reproduce), [sampling study](sampling.md), [earlier timing test](early.md#replay) and [heat-flow comparison](thermal_history.py). Use the [public XA recordings](https://service.iris.edu/fdsnws/dataselect/1/). Read S15 SHZ at its nominal 53 slots per second. Split each trace separately. Within each 530-slot block retain adjacent valid pairs only, require at least 390 and some variation, and take their root mean square change. Use the median of those block scores. Require 180 blocks per hour or 30 per ten minutes. The one-second test uses the same calculation with the shorter blocks described above.

The [hour script](dial.py) and [minute script](minute.py) save SHA-256 hashes, coverage and labels. For the [seasonal checks](rounds.py) the input tables also include [spectral ratios](power_dates.csv) and [baseline means](offset_days.csv). The [thermal replay](cooling_share.py) takes cable medians within three hours of each observation, requiring three samples spanning at least three hours. See [individual comparisons](cooling_pairs.csv).

```sh
for script in dial excursions minute rounds cooling_share
do
  uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B "$script.py" --check
done
```
