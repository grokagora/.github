# What happened when we took away the full-moon calendar?

**All three total eclipses fell out of the first ten.** The selected rule needed 55 candidate days to include the three totals across 1,369 days of Apollo recordings. Their peaks remained within 17 minutes of maximum eclipse. We keep the [original result](README.md) for a shortlist of 47 full moons, with a much narrower interpretation.

[Original plan](https://github.com/grokagora/.github/commit/6e4efa7) · [Every day and method](days.csv) · [All false matches](background.csv) · [Sunrise study](dawn-results.md)

## A test of false matches

We already knew the three total eclipses. The new comparison exposes all days from January 1, 1974 through September 30, 1977, including 1,181 days that did not touch any of the earlier three-day clips. The scoring program received no lunar phase or time-of-month input. The [rules](rules.json) were unchanged. We used the UTC hour and half hour for the new grid and ranked each day by its strongest 12-hour match. This shifts the sampling grid relative to the earlier clips. We tested 65,689 centers, 64,909 of which had enough data. All 1,369 dates had an eligible center.

| Eclipse | Earlier three-day rank | All days | UTC peak | Error vs NASA UT |
| --- | ---: | ---: | --- | ---: |
| [Nov 18, 1975](https://eclipse.gsfc.nasa.gov/LEplot/LEplot1951/LE1975Nov18T.pdf) | 1 | 15 | 22:30 | +6m 34s |
| [Nov 29, 1974](https://eclipse.gsfc.nasa.gov/LEplot/LEplot1951/LE1974Nov29T.pdf) | 2 | 55 | 15:30 | +16m 38s |
| [May 25, 1975](https://eclipse.gsfc.nasa.gov/LEplot/LEplot1951/LE1975May25T.pdf) | 3 | 16 | 06:00 | +11m 59s |
| [Jun 4, 1974 · partial](https://eclipse.gsfc.nasa.gov/LEplot/LEplot1951/LE1974Jun04P.pdf) | 8 | 34 | 23:00 | +44m 01s |

The original grid moved with each three-day clip. Here the last total requires 52 extra dates under review, 50 of which are outside the earlier clips. In practice you would not know which of these 55 were the targets without checking. The timing criterion passed for the totals and the retrieval criterion failed. The scan step is 30 minutes.

| Reader | Total eclipse ranks, sorted | Days through last total |
| --- | --- | ---: |
| Selected 51-sample pair | 15, 16, 55 | 55 |
| One-second pair | 27, 41, 76 | 76 |
| Adjacent pair | 50, 308, 323 | 323 |
| 30 seconds apart | 61, 64, 91 | 91 |
| Full frequency bands | 45, 49, 70 | 70 |
| Full energy | 60, 65, 83 | 83 |

## What fooled the reader?

At each of the [first three peaks](breakdown.csv), the median comparison level at Apollo 14 was zero. Even a small positive difference put the normalized station score above 0.99998. Only one other station qualified in each case. Its scores were 0.05889, 0.01505 and −0.00200. With two qualifying stations the median is their average. This explains the high ranking. It cannot tell us why the signal level changed.

We used this failure to try the [weakest of three sites](agreement-results.md) after scoring. That is a new analysis on the same events.

Five of the top ten peaks fell within 24 hours of smooth-horizon sunrise or sunset at one of the three sites. Across all dates, 451 peaks did. The first four peaks used only two eligible sites. Across all days, 184 peaks did. These are diagnostics. No dates were removed.

The first two peaks came at 21:30 UTC on August 18 and 07:00 on August 19, 1977. The [NASA operations log, page 167](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=167) lists data losses at all stations during higher-priority tracking. The two 12-hour scoring windows overlapped 101 and 135 minutes of listed losses respectively. Neither peak time itself was in a listed outage. Consecutive UTC days can reflect the same disturbance.

The third and fourth peaks were January 16 and October 16, 1975. The [January](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=22) and [October](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=318) reports do not show analogous losses on those dates. The [calibration archive](https://doi.org/10.5281/zenodo.15715187) includes long-period calibration commands near some candidate times, which cannot directly establish a link to short-period amplitudes. We have no definitive explanation for these false matches.

## Measurements and costs

We downloaded 23,337,213,952 bytes of [XA](https://www.fdsn.org/networks/detail/XA_1969/) short-period and timing records in 229 requests with overlapping clock padding. The [restored timing archive](https://doi.org/10.3847/PSJ/ac87af) and earlier [alignment code](prepare.py) are shared by all methods. [Recorded elapsed times](continuous_time.csv) are nanoseconds. They cover one local pass, with method order randomized per input. The headers read and align represent decoding and clock adjustment. Method times include reducing the signal to half-hour summaries.

* Reading took 32.53 seconds, and alignment took 223.82 seconds.
* The selected pair took a further 3.54 seconds. Adjacent pairs took 3.66, exact one-second pairs 3.57, and 30-second pairs 3.56.
* Full energy took 12.48 seconds and full frequency bands 45.36.

These times exclude network transfers, cache writing, ranking and discovery costs. The different methods received the same aligned signals. The common cost dominates.

## Reproduce

These checks use Python 3.12 and no added dependencies. The [independent scorer](verify_days.py) iterates through all half-hour windows and reconstructs 8,214 daily results from the [compressed half-hour table](halfhours.csv.gz). It shares the clock correction and measurements. The other two checks reproduce the diagnostics and station scores.

~~~sh
python3.12 -IBS verify_days.py
python3.12 -IBS review_days.py --check
python3.12 -IBS breakdown.py --check
~~~

For a full replay use the original [waveform environment](README.md#reproduce) or set one up below. From a clean directory within this checkout, allow about 35 GB of free space including reserve. Observe [EarthScope usage limits](https://docs.earthscope.org/user-limits). The downloader works serially, respects server retry delays and resumes from cached files. The archive can take multiple quota windows. It checks all files against the [SHA-256 manifest](continuous.sha256).

~~~sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python numpy==2.5.5 scipy==1.18.1 obspy==1.5.2
PY=.venv/bin/python
"$PY" continuous_fetch.py
"$PY" continuous_bins.py --check
"$PY" continuous.py --check
~~~

The binning program caches summaries and source hashes per six-day file. Use a fresh checkout for a new waveform calculation. Timing records are machine specific and left untouched in check mode.
