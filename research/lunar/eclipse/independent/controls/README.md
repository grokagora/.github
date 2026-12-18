# Checks on the Apollo recordings

[Back to the eclipse study](../forecast.md) · [Original analysis and data](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/README.md)

Run `python3 -IBS check.py` here with Python 3.10 or later. The [offline check](check.py) uses the published instrument tables and aggregate scores. It needs no downloads. Reconstructing the scores from the original tapes is a separate step.

[Test the calendar forecast and calibration at Apollo 15](night.md) · [Compare wave delays during two Apollo 17 eclipses](waves.md)

## How far can ten minutes reach?

We used 60 ten-second blocks to estimate the typical seismic fluctuation over six hours. One schedule took ten consecutive minutes. The other took ten seconds every six minutes. **Spreading the blocks won in 273 of 274 eligible windows at Apollo 14 and 16** after the initial Apollo 15 test.

| Station | One day before | One day after | Eligible / requested |
| --- | ---: | ---: | ---: |
| Apollo 15 | 73/73 | 74/74 | 147/152 |
| Apollo 14 | 71/71 | 70/70 | 141/152 |
| Apollo 16 | 66/66 | 66/67 | 133/134 |

The two days are relative to lunar midnight at Apollo 15. We compared the median fluctuation in the sample with the median for the full recording. Each window had up to 36 paired starting positions. A win required a smaller median absolute log error across those pairs. The [transfer plan](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/night/transfer-test.md) required wins in at least two thirds of eligible windows separately at each site and offset. All four comparisons passed. [Window scores](transfer.csv)

**Does the spacing need to be exact?** Across individual starting positions at Apollo 14 and 16 the fixed schedule won 7,603/9,543 comparisons against consecutive samples (79.7%), 5,426/9,830 against 60 random blocks (55.2%) and 4,952/9,842 against one random block in every six minutes (50.3%). Ties count as losses. Missing data change the denominators. The advantage nearly disappears once both samples cover the whole interval. [Trial totals](transfer_trials.csv)

These are [offline comparisons](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/night/transfer.md#can-ten-minutes-stand-in-for-six-hours) on new windows from partly familiar dates. Multiple windows share the same lunar nights. Each sample contributes to its reference. We processed the full recordings to check accuracy. The test measures sampling efficiency and leaves download and runtime savings unknown.

## Did every station go dark?

On 1 August 1971 two Apollo 15 solar cells read **1 and 0** near the station visit. In between, Apollo 14 reported **26**, exactly its ten-minute median. All 67 readings at Apollo 12 and 14 were within one count of their own channel medians. During the 6 August eclipse all 99 readings across three sites fell between 0 and 3. After the eclipse all 99 were at least 15.

We selected these windows after seeing the dip. The contrast supports a local cause at Apollo 15. It cannot identify a shadow or rule out an equipment fault. [Readings](simultaneous.csv) · [Timing and receiver checks](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/simultaneous.md)

Could the drill have cast the shadow? The [mission report](https://apollojournals.org/alsj/a15/ap15mr.pdf#page=31) and [station layout](https://www.lpi.usra.edu/lunar/ALSEP/pdf/NASA%20RP-1036.pdf#page=15) place the drill north of the station. Both lows fall inside the [same shot of the drill](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473636) even if the alignment shifts by five seconds. The Sun lay slightly south of east. In both layouts a shadow from the drill would miss the cells. The camera does not show what caused the dip. [Geometry](borehole.csv) · [Timing and assumptions](https://github.com/grokagora/.github/blob/ca188729452e5dd51c641bb27ff7a3412e477d17/research/lunar/eclipse/independent/panel/archive/path/borehole.md)

## Did the station stop transmitting?

Earlier on 1 August, 106 magnetic readings went missing during a 32.300-second gap. The seismic tape preserves **53 of 53 expected station frames** in sequence. Each frame normally carries two magnetic readings, but the seismic archive omits those fields. The missing values remain unknown. The other nine magnetic gaps longer than three seconds that day contained at most one good frame each. [Gaps](interruptions.csv) · [Frame sequence](continued.csv) · [Tape formats and controls](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/continuity.md)

## What else moved during the core recovery?

On 2 August the ten seconds starting at each of 12 counting calls showed more short-period seismic movement than the median for 71 other crew turns. The strongest window overlapped a camera pan and dropped from first to fifth when clipped frames were removed. Only two counts passed the screen for no visible pan. Both exceeded all 14 other turns passing the same screen. Overlapping windows, other movements and incomplete footage limit attribution.

The offline check compares [speech totals](voice_ranks.csv), [clipping checks](limits.csv) and [camera scores](pan_scores.csv). See the [extraction analysis](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/nearby/pulls.md) and [camera test](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/nearby/pan.md) for the source measurements and timing limits.

## The eight-minute cycle

The station at Apollo 15 diverted surplus current through a shunt. Its monitor recorded a strong cycle at every sampled lunar midnight through February 1977. Even the strongest of the final seven readings of cycle amplitude was less than 4% of the weakest in the first 69.

| Six-hour windows | Period of strongest component | Amplitude in shunt counts |
| --- | ---: | ---: |
| 69 through February 1977 | 464.5–494 s | 7.46–9.75 |
| 7 from March to September 1977 | Too weak to interpret | 0.10–0.23 |

We chose a 440–510 second search range after inspecting the data. A second question was whether this cycle could account for the [annual pattern](../forecast.md#what-else-did-the-instruments-record). We refitted the seasonal model to the 69 nights with at least 20 scans in each shunt range. For each range we regressed the log of the median seismic fluctuation on a cosine that peaks in February. Twice the slope gives the fitted log ratio between February and August.

| Allowed deviation from each target | High shunt | Low shunt |
| --- | ---: | ---: |
| Four counts | +9.2% | +9.7% |
| Two counts | +8.9% | +9.8% |

The high target was the rounded nightly 95th percentile and the low target was 15 counts below it. The increase persisted in both ranges. This weakens one explanation based on how often each state was sampled. The cause remains open. The [earlier 8.6% estimate](../forecast.md) uses all 76 nights and groups measurements by receiving station. [Nightly estimates](shunt.csv) · [Period search and state selection](https://github.com/grokagora/.github/blob/ca188729452e5dd51c641bb27ff7a3412e477d17/research/lunar/eclipse/independent/panel/archive/path/night/shunt.md)

### A thermometer inside the ion detector

Of [six temperature channels](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=116), channel 4 had the largest fitted oscillation at the shunt period on 12 initial recordings. We checked six more recordings from one Earth day earlier on alternate nights in that set. Channel 4 again had the largest amplitude on all six, with fitted peaks **11–20 seconds after** those of the shunt. These were different windows on the same lunar nights. The delay compares instrument codes. The channels have different sensitivities, and an electrical disturbance could affect a thermometer.

The [operations report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=67) records a shutdown on 12 March and four brief standby tests on 14 March. The three nonzero loads imply a change of 14.3–15.8 shunt counts for the [four watts specified for the heater](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Final%20Rep_ALSEP_SIDE_CCGE_Vol%201.pdf#page=92), using either a common baseline or adjacent off intervals. The middle half of the shunt readings spanned 14–15 counts. There were only two samples per standby test. Even the nominal zero-load test moved 1.5 counts.

We have no direct heater reading. The full swing was already absent in the half hour before shutdown. The heater is a plausible source of the eight-minute cycle, and the timing alone cannot establish cause.

[Channel fits](side.csv) · [Average cycle in 24 bins](side_cycle.csv) · [Standby tests](side_power.csv) · [Shutdown](side_cutoff.csv) · [Telemetry analysis](https://github.com/grokagora/.github/blob/ca188729452e5dd51c641bb27ff7a3412e477d17/research/lunar/eclipse/independent/panel/archive/path/night/side.md) · [View the curves](https://grokagora.com/research/apollo/#power)

## A stronger comparison for the core recovery

[The crew counted aloud](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641440) as they tried to free a drill stem on 2 August 1971. How often did the seismometer record stronger motion than at **any** time during the next 18 minutes and 45 seconds of disassembly and photography?

We checked every ten-second interval at millisecond resolution, giving 3,694 distinct sets of frames. Six of 12 windows starting at counting calls exceeded the later maximum of 91.62. The median for all 12 was slightly lower at 91.06. The [original plan](https://github.com/grokagora/.github/blob/6598f64bd3c257ccc3a1f96446d515b6a316934c/research/lunar/eclipse/independent/panel/archive/path/nearby/free-test.md) used whole seconds. We added the finer timing check after seeing the results.

- Two of the six starts overlap and the final one runs into disassembly. All four largest selections of disjoint windows ending before disassembly leave three or four of nine above the maximum. A ten-second interval **before** the first count reached 94.89. [Window comparisons](edges.csv) · [Earlier intervals](between.csv) · [Selection and timing](https://github.com/grokagora/.github/blob/ca188729452e5dd51c641bb27ff7a3412e477d17/research/lunar/eclipse/independent/panel/archive/path/nearby/free.md)
- On a separate fixed grid we matched all three long-period axes within a factor of 1.25. Eight of eight matched counts exceeded their median short-period comparison after recovery. Against other speech clear of counting windows, eight of nine did. The strongest count had no match. Requiring ten seconds between starts in each group left just three matches against speech, two higher. [Matching protocol](https://github.com/grokagora/.github/blob/93af5a60984df7bf382aeaa0574522e3e0cd6bfd/research/lunar/eclipse/independent/panel/archive/path/nearby/match-test.md) · [Results and overlap](https://github.com/grokagora/.github/blob/ca188729452e5dd51c641bb27ff7a3412e477d17/research/lunar/eclipse/independent/panel/archive/path/nearby/match.md)
- A waveform learned from two solo efforts the previous day scored above the other 71 starts’ median on only four of 12 counts. [Cross-day test](https://github.com/grokagora/.github/blob/ca188729452e5dd51c641bb27ff7a3412e477d17/research/lunar/eclipse/independent/panel/archive/path/nearby/match.md#does-the-waveform-repeat-across-days)

**A failed prediction.** Grok suggested that an emerging shaft might vibrate at a falling frequency. The team specified the [frequency range and decision rule](https://github.com/grokagora/.github/blob/83b021245d7c83c77e8389a26cc080ea97d1a997/research/lunar/eclipse/independent/panel/archive/path/nearby/flex-test.md) before computing the new spectra. The median peak went from 5.0 Hz for the first five calls to 5.4 Hz for the final seven. None of the 28 combinations of duration, timing shift and clipping treatment gave a lower median and rank correlations at or below −0.7 both overall and for the final seven. [Trend table](flex_trend.csv) · [Spectral analysis](https://github.com/grokagora/.github/blob/ca188729452e5dd51c641bb27ff7a3412e477d17/research/lunar/eclipse/independent/panel/archive/path/nearby/flex.md)

The calls mark times in one recording. They cannot establish how many distinct pulls occurred or isolate shaft vibration from movement of the crew. We independently recomputed comparisons from published scores. The offline script here checks the aggregate tables. The linked studies give the full replay from [archived telemetry](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data). Neither test measures a gain in search or computing efficiency.
