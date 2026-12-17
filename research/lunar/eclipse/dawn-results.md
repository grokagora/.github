# A lunar morning in one bit per half hour

**Our one-bit detector found 49 of 84 station sunrises within one hour. The full-valued reader found 50.** Including masks and the trained parameters, the compact version used 40,538 bytes against 496,590. At least one of the three instruments matched on each of 28 lunar cycles. Only five cycles had all three matches. **The test fell short of our 63-hit target.** The one-bit reader made 35 false calls at the one-hour tolerance.

[Replay in a browser](https://grokagora.com/research/apollo/dawn/) · [All alarms and errors](dawn_alarms.csv) · [Download the packed stream](dawn.bin) · [Continuous eclipse test](continuous-results.md)

## Two kinds of sunrise

At Apollo 15, the Sun as seen from a smooth Moon crossed the horizon at 22:10:36 UTC on July 15, 1975. The first direct ray to clear the mapped ridge arrived in our model at 14:12:33 UTC on July 16, **16 hours later**. The first time is the target of the signal search. The second is a topographic calculation. We did not have a camera watching that event.

We [matched the predicted skyline](geometry/register.md) to a [1971 Apollo photograph](https://www.apollojournals.org/alsj/a15/images15.html#11055) near the instruments. The modeled first ray clears a ridge roughly 25.7 km away. We omitted the relevant strip while fitting the camera and found the projected ray about one pixel from the visible edge. The camera fit is exploratory. The photograph checks the direction, four years before this particular sunrise.

## The earlier test plan

An attempt to find eclipses in continuous Apollo data exposed recurring activity near local dawn. We inspected early examples, [defined both tests](https://github.com/grokagora/.github/commit/0c51d00), and [fixed the readers](https://github.com/grokagora/.github/commit/9d816ae) before scoring the later mornings. The terrain calculations used independent map data. The test period contains later observations from the same three instruments and landscape. Prior studies of the archive, including our analysis of eclipses near full moon, used other intervals from the same years.

This is a test of the [lab’s thesis](../../thesis.md). The AI proposed retaining a thresholded summary and comparing sequences rather than choosing the largest bursts. A supervised search chose which measurement to keep, the threshold, the pattern length and the weights. This is a familiar type of pattern matching. We have no evidence a person could not have designed it.

* Develop using January 1974 through June 1975. The 55 training mornings gave 50 hits for the bit reader and 48 for the real-valued reader. We selected settings on those examples.
* Hold back July 1975 through September 1977, 823 days per station. The search compares four-day patterns in the bit streams with no dates, phase or predicted solar times as inputs. It uses 28 choices per station based on the record length and a mean lunar month. Keep choices at least 72 hours apart.
* Compare to all 28 later [radial dawns](geometry/horizon.md) per site. These are geometric center crossings on a level Moon. We used the real clock for signal alignment and evaluation. A timing estimate can precede the signal because this is retrospective and uses later measurements.
* [Rules and costs](dawn_rules.md) identify all inputs. At Apollo 14 the selected bit summarizes two frequency bands. At Apollo 15 it thresholds a statistic on adjacent pairs. At Apollo 16 the two readings are separated by 51 samples. Gaps retain a separate validity mask.

| Reader | Apollo 14 | Apollo 15 | Apollo 16 | ≤30 min | ≤60 min | ≤3 h |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| One bit | 10 | 18 | 21 | 38 | 49 | 60 |
| Full values | 5 | 21 | 24 | 42 | 50 | 55 |
| Extrapolate a 29.53059-day month | 4 | 5 | 4 | 6 | 13 | 53 |
| Coverage alone | 0 | 0 | 0 | 0 | 0 | 0 |

Station columns use one hour. The one-bit and full-valued readers shared 40 hits. Nine were unique to the former and ten to the latter. The input masks had 31,527, 37,769 and 37,980 valid slots out of 39,504 respectively. Apollo 14 had both the most gaps and the fewest hits. The full-valued reader did better at two of three sites. The later performance dropped relative to training. We cannot assume the same accuracy at a new site.

The period baseline gets the true last morning before July 1975 and cannot reset. With a known date and station position, an ephemeris gives the answer directly. The coverage control compares missingness against its early average pattern. Long gap-free stretches tie and favor earlier choices, so this is a weak diagnostic. The 84 station mornings share 28 cycles. The observation that every cycle had at least one match is a descriptive finding after scoring. It does not supply a way to know in advance which station to trust.

## What was saved

| Test data and parameters | One bit | Full values |
| --- | ---: | ---: |
| Measurements plus validity masks | 29,628 B | 488,862 B |
| Station rules as compact JSON | 10,910 B | 7,728 B |
| Combined | 40,538 B | 496,590 B |
| Combined after separate gzip compression, level 6 | 12,132 B | 352,947 B |

[dawn_size.py](dawn_size.py) checks that the 32-bit representation still produces the full reader’s picks. The combined size drops 91.8% before gzip. The size comparison excludes shared code, reference dates and the website. It concerns a representation for this one task. It cannot replace the original data for studying individual seismic events. We downloaded and aligned full records, including roughly 23.3 GB of compressed archive data across development and evaluation. [Time accounting](continuous-results.md) covers the common signal pipeline. No end-to-end speed claim follows from the file sizes.

## Does the skyline predict the changes from month to month?

A [separate test](skyline.csv) starts with known radial sunrise. Using a different measurement from the bit reader, it chooses the highest half-hour energy in the next 24 hours, with at least 36 usable bins. The [terrain model](geometry/terrain.md) predicted first light before scoring. Each method uses one site-specific constant fitted on the early mornings. We evaluate the timing error against the later energy peaks.

| Test station | Usable | Median first light after radial dawn | Median peak after radial dawn | Fixed delay | Fixed solar angle | Terrain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Apollo 14 | 24/28 | 5.10 h | 6.66 h | 39.90 | 39.88 | 38.16 |
| Apollo 15 | 28/28 | 15.67 h | 16.63 h | 61.90 | 62.90 | 50.11 |
| Apollo 16 | 28/28 | 1.66 h | 2.37 h | 41.78 | 41.72 | 40.91 |
| All | 80/84 | | | 48.26 | 48.58 | 43.31 |

The last three columns give mean absolute error in minutes after capping individual errors at three hours. Uncapped errors were 124.92, 125.28 and 120.18 minutes. Taking a maximum can pick an unrelated burst. Terrain helped at each station but saved about 10% overall against the better alternative, below the required 20%. **This test also missed its target.**

The [1974 cable temperatures](catalog/cable_dawn.md) support rapid warming near 16½ hours after radial dawn at Apollo 15. Their cadence was usually about two hours. No data qualified at our stricter 15-minute cadence. These measurements were confined to development. [Apollo 14 solar cells](geometry/terrain.md#historical-comparison-at-apollo-14) provide a second historical check on local illumination.

Apollo operators [used seismometer readings in 1972](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1972.pdf#page=144) and [later work](https://doi.org/10.1029/2023JE008153) studied the daily pattern in short-period data. The new comparison concerns compression and timing. Hardware, equipment activity and lunar material can all respond to heating. These data do not establish which source dominates.

## Reproduce

From this directory the saved data support an offline replay with Python 3.12 and no added dependencies.

~~~sh
python3.12 -IBS verify_dawn.py
python3.12 -IBS compare_dawn.py --check
python3.12 -IBS check_skyline.py
~~~

For the training and signal processing code, use the [continuous replay environment](continuous-results.md#reproduce). The independent bit verifier shares the measurements and fitted rules. It checks every alarm by direct weighted summation. The public browser decoder uses the packed bytes and reproduces all 84 selections without loading the waveforms.

~~~sh
"$PY" dawn.py train --check
"$PY" dawn.py test --check
"$PY" dawn_size.py
"$PY" skyline.py --check
~~~
