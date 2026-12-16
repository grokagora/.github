# The April signal found by listening at two sites

**28 April 1977, 21:04:16.750 UTC.** Two short-period seismometers picked out a pattern associated with A74, a recurring family of deep moonquakes. The prediction held at two more instruments, one at Apollo 14 and a gravimeter at Apollo 17. It then passed all eight long-period tests at Apollo 12, 14, 15 and 16. In particular Apollo 12 had no part in the search or the first validation.

This is a third candidate alongside the [March and May signals](../README.md). The closest [expanded Apollo catalog](https://pds-geosciences.wustl.edu/missions/apollo/seismic_event_catalog.htm) start is 92 minutes 16.75 seconds earlier. The reported time is an alignment anchor. The source time and position remain unknown. A short-period catalog window on Apollo 16 overlaps the anchor. Its strongest 8 Hz burst predates the anchor by almost 16 minutes.

## From 200 hours to two predictions

We began by opening the short-period channels for the [two previous candidates](#the-first-two-candidates). They matched the A74 pattern at all six site and date combinations. We then asked whether short-period records alone could find something else.

We [set the rules](search.md) before opening the additional short-period traces. The search covered **199.829 hours** on [18 reserved work tapes](coverage.csv) in 1976 and 1977. These tapes were already in the archive because earlier work had studied other instrument channels near suspected or known events. That biases the sample toward active times. Exposure sums the usable tape intervals. It cannot give an unbiased lunar rate.

For four families we stacked known signals from the [fixed training list](../offsets.csv). We tried every 1/16 second on each tape with complete data for the eight-minute test. The two short-period seismometers at Apollo 15 and 16 had to agree on the family, time and sign. After requiring 30 minutes between selections there were [two peaks](peaks.csv).

| Peak | Pattern | Apollo 15 score | Apollo 16 score | Nearest expanded entry |
| --- | --- | ---: | ---: | --- |
| 28 April 1977 at 21:04:16.750 UTC | A74 | 13.39 | 9.04 | Unclassified, 92 min earlier |
| 29 April 1977 at 19:56:23.5625 UTC | A6 | 19.00 | 11.00 | A6, 36.44 s later |

Scores are deviations from the tape median divided by 1.4826 times the median absolute deviation. They are descriptive. A work tape often crosses midnight. File 15.12 uses day 119 (29 April) as its reference, so an offset of −10,543.25 seconds lands on 28 April.

The scan missed other signals. Of the [28 leave-one-out training checks](training.csv), 27 met a descriptive shift-rank cutoff of 0.01. The 10 April 1976 A22 example at Apollo 16 missed badly. A74 did not share that failure.

## Did other instruments see the predicted A74 pattern?

We published the [two times](peaks.csv) before opening the reserved Apollo 14 short-period data. The [first checks](sites.csv) were a short-period sensor at Apollo 14 and a different instrument, the lunar surface gravimeter at Apollo 17. We also [froze an additional long-period test](long.md) before decoding those [components](long.csv) for these predictions.

| Site | Channel | Correlation | Comparison times at least as high |
| --- | --- | ---: | ---: |
| 14 | Short period | 0.381 | 0 / 37,618 |
| 17 | Gravimeter | 0.264 | 0 / 37,876 |
| 12 | Long period, early / late | 0.125 / 0.119 | 0 / 38,115 and 0 / 38,115 |
| 14 | Long period, early / late | 0.216 / 0.104 | 0 / 37,617 and 1 / 37,617 |
| 15 | Long period, early / late | 0.251 / 0.129 | 0 / 38,116 and 0 / 38,116 |
| 16 | Long period, early / late | 0.255 / 0.143 | 0 / 37,606 and 2 / 37,606 |

The short-period and early long-period windows ran from 120 to 600 seconds after the anchor. The late window ran from 660 to 1,140 seconds. The gravimeter test used the first 600 seconds. Each long-period score averages two horizontal components plus the vertical where available, omitting the vertical at Apollo 14. All 22 component-window correlations were positive. The known A6 also passed every follow-up. We had already seen its long-period and gravimeter behavior.

Each rank compares a signed correlation, allowing a quarter second of timing adjustment, to the same test at every valid whole-second shift over 20 minutes away. The rank fraction adds one to numerator and denominator. Each check required a fraction at most 0.05/16. Shifted windows overlap and the instruments share telemetry. The comparisons are correlated, so multiplying ranks would give a misleading probability. This test concerns association with a known waveform. It cannot establish historical priority.

For [listening and inspection](waveforms.json), each site has one trace and its reference on the same +120 to +600 second interval. Each pair is filtered, amplitude-limited, centered and scaled to unit RMS at 16 samples per second. The displayed Apollo 12 value uses the vertical alone. The eight-minute gravimeter value of 0.276 differs from the ten-minute test above.

## What else could explain it?

* **Another known family.** We compared the April signal with individual, non-training [long-period records](rivals.csv) using the [previous comparison procedure](../rivals.py) and the separate PSE archive. Both horizontal channels at Apollo 15 and 16 in both windows shared a single lag and polarity. All six usable A74 references (0.134 to 0.282) beat all 160 alternatives from 62 other groups. The strongest alternative was A26 at 0.083. Another 24 records lacked complete comparison data. This uses the same sites as the search.
* **A tape fault.** Across all five [work-tape records](telemetry.csv) we found no synthetic timing flags, no step over 0.606 seconds and no exact duplicates of the 267 tested 32-frame blocks elsewhere on the same tape or in the three A74 training tapes. Long-period and gravimeter readings never hit the digital limits during the checked intervals. No short-period samples hit them in the matched eight minutes.
* **Frame harmonics or channel leakage.** At zero additional lag the short-period correlations at Apollo 14, 15 and 16 were 0.372, 0.425 and 0.403. Removing frequency bins within 0.1 Hz of multiples of the nominal 53/32 Hz frame rate left 0.324, 0.449 and 0.426. Separately removing least-squares projections onto same-site long-period channels at all nine lags from −0.25 to +0.25 seconds left 0.367, 0.407 and 0.340. Using another site's template at zero lag yielded at most 0.082 in absolute value. [These diagnostics](artifacts.csv) test simple forms of leakage. They cannot exclude all instrumental effects.
* **Frequency.** The short-period search used 1.4–2.4 Hz. In the adjacent 2.45–3.1 Hz band April correlations remained 0.282, 0.418 and 0.276. The higher band was inconsistent for the earlier candidates. It even gave weak negative correlations at two March sites. These bands are diagnostic and filter responses overlap.

## The first two candidates

The [initial protocol](protocol.md) used the same A74 timing without inspecting short-period scores first. [All six comparisons](matches.csv) exceeded every one of their 31,743 to 35,329 shifts. All nine leave-one-out checks and all nine available comparisons on other known A74 events passed. Apollo 14 lacked three of the four other known records.

| Candidate | Apollo 14 | Apollo 15 | Apollo 16 |
| --- | ---: | ---: | ---: |
| 11 March 1976 | 0.243 | 0.362 | 0.242 |
| 28 May 1977 | 0.186 | 0.223 | 0.269 |

These instrument channels are distinct from the original horizontal discovery channels, but the choice of times and sites was informed by those observations. The same instruments share ground motion, packaging and clocks.

## When did the thermal bursts occur?

The [short-period survey](https://doi.org/10.1029/2023JE008153) describes Type 1 as a 4 and 8 Hz resonance and Type 3 as an 8 Hz resonance. Its Section 4 explains how one entry can cover several events. We used the [survey tables](https://doi.org/10.5281/zenodo.8373651) and the original [JAXA work tapes](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data). We measured power in 3.7–4.3 and 7.7–8.3 Hz with ten-second Hann periodograms, before amplitude clipping. We expressed each band in decibels relative to its median across valid bins on the same tape. For Type 1 the peak maximizes their mean in decibels. For Type 3 it maximizes the 8 Hz band alone. Times are bin centers relative to the A74 anchor. We chose the exact bands during exploration.

| Entry | Sensor | Peak relative to anchor | Excess at 4 / 8 Hz |
| --- | --- | ---: | ---: |
| March, 8024 | Apollo 14 | +655 s | 37.0 / 37.2 dB |
| April, 7335 | Apollo 16 | −955 s | 14.9 / 14.5 dB |
| May, 9453 using the calendar | Apollo 15 | −185 s | 24.3 / 35.1 dB |
| May, 9467 using the day-of-year field | Apollo 15 | +3,635 s | 13.4 / 9.2 dB |

Each [peak](thermal.csv) falls outside the A74 short-period match from +120 to +600 seconds. The April Type-3 interval runs from 20:44 to 21:06 UTC, ending 16.75 seconds before the tested short-period interval. The two May rows reflect conflicting date fields. They are alternate readings of the table, not a count of physical events. The timing separates the strongest measured bursts from the matches, though weaker activity can overlap. We cannot assign one physical cause to every signal in a catalog window.

## Reproduce

The original plans and timestamps are [short-period test](protocol.md) at 81c48aa, [reserved search](search.md) at 6b9e3b2, [peaks](peaks.csv) at 748402b and [long-period follow-up](long.md) at d0153f7. The work-tape word exclusions follow the [Apollo data cleaning study](https://doi.org/10.1029/2025EA004710). The comparison checks are offline and use Python's standard library.

~~~sh
python3 -I check.py
~~~

For full replay first populate the [parent study caches](../README.md) including the earlier gravimeter control and target tapes, the earlier reference library and [short-period tables](../../catalog.py). From this directory run the following.

~~~sh
for study in sp search reserved long sources_short thermal artifacts display
do
    uv run --python 3.12 "$study.py" --check || exit 1
done
~~~

The three detection programs use the existing archive and filter routines. The later tests examine other channels of that archive. The short-period detector uses the nominal 53 Hz telemetry grid and omits the non-seismic word positions before interpolation. The long-period follow-up uses filtered counts directly. The individual-reference cross-check instead uses the original PSE response correction.
