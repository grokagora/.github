# Do the Apollo waveforms still match after twenty minutes?

**Yes at Apollo 15 and 16 for both [original candidates](../README.md).** We aligned each event once from the original search. At those exact times we could still identify the pattern in minutes 20–30, beyond the 19-minute end of that search. Neither date had a stronger match at any of the tens of thousands of other times tested. An attempt to predict when the pattern would strengthen across three sites for a [different candidate](../short/peaks.csv) failed.

## Beyond the search window

The [edge protocol](protocol.md) was fixed at commit `3a283ab`. The two horizontal channels at each instrument contributed equally. We used the original training signals and checked both windows against corresponding samples before the anchor. Each rank compares the mean correlation across Apollo 15 and 16 to valid same-day shifts more than 40 minutes away. The overlapping shifts are descriptive comparisons. They cannot establish a probability of a quake.

| Test at Apollo 15 and 16 | 11 March 1976 | 28 May 1977 |
| --- | ---: | ---: |
| Early correlations | 0.333, 0.125 | 0.110, −0.210 |
| Early shifts scoring as high | 96 / 79,556 | 54,491 / 73,003 |
| 20–30 minute correlations | 0.140, 0.291 | 0.035, 0.113 |
| 20–30 minute shifts scoring as high | 0 / 76,228 | 0 / 68,214 |
| Best joint delay within ±1 s, late | 0 s | 0 s |

Both late tests pass. May is the weaker match. Its individual station 15 maximum lies at −0.875 s, while station 16 peaks at zero. At each date the primary pair failed to match in both corresponding pre-event windows, as expected. The early test passed for March only. We examined 32–78 s at Apollo 15 and 64–78 s at Apollo 16, based on the training data and published relative compressional picks. We did not independently measure the compressional arrivals.

* Three of four known A74 controls passed each test. The 17 March control failed the early criterion and lacked a valid late window. No pre-event comparison passed among these four controls. One of those comparisons lacked usable data.
* An additional pairing of Apollo 12 and 14 gave **ambiguous results** in March. No shift beat the late prediction, but the mirrored pre-event comparison passed too, with 50 of 76,248 shifts scoring as high. The same extra pair failed both comparisons in May. We have no established explanation for the March pre-event match.
* We used different samples at the same stations. The anchors, daily noise estimates and sliding search remain linked. The result supports a long, repeatable tail of motion. The late samples do not independently locate a physical source.

[All 28 comparisons and peak delays](edges.csv) · [Waveform analysis](edges.py)

## How the signals build up

We explored a way to time the increase in the pattern shared by multiple recordings. Multiply two centered, RMS-normalized traces, then average the products over channels, pairs of recordings and samples in each second. A positive value means the traces tend to move together. For the first six minutes, find the upward step that best fits this time series, leaving at least 30 seconds on either side. An abrupt rise in shared power can occur after the direct wave arrives, especially in the presence of [scattering](https://doi.org/10.1029/2011JE004042) and instrument noise.

| Comparisons used | Apollo 17 | Apollo 15 | Apollo 16 | Apollo 14 | Apollo 12 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Three known training events | 142 s | 164 s | 191 s | 259 s | 277 s |
| The two candidates alone | 146 s | 170 s | 188 s | 100 s | 39 s |
| All five recordings per site | 142 s | 165 s | 190 s | 259 s | 283 s |

At the first three sites the candidate-only estimates were within six seconds of those from the three known events. At the two more distant sites they were far off. The order of the five estimates in the combined calculation agrees with increasing distance from the nominal [catalog location](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-apollo_seismic_event_catalog/data/nakamura_2005_dm_locations.csv), using [Apollo experiment coordinates](https://nssdc.gsfc.nasa.gov/planetary/lunar/lunar_sites.html). Location uncertainties, differences in filtering and the way we chose the events limit any distance interpretation.

The [sensitivity table](timing.csv) varies the endpoint and omits each event in turn. Rows labelled March or May compare just that candidate to the three training examples. This exploration used the original passive seismic processing and the measured gravimeter offsets. We also looked at the common stations on the four known transfer examples before proposing the next test. No result here establishes new travel times, source coordinates or a model of lunar wave speed.

## Where the prediction failed

For the additional signal at 21:04:16.750 UTC on 28 April 1977, we knew the short-period and gravimeter scores. We [fixed a new test](rise.md) at commit `9c25956` before examining this candidate's rise times. We required the order and times of the three rises to agree within 20 seconds of their predictions.

We decoded the original work tapes directly for all three sites, aligned each station using only minutes six through ten and applied the step test to the first six minutes. We checked all four template families and 2,000 other times on each tape.

| Target | Expected rises at S17, S15, S16 | Measured rises | Miss |
| --- | --- | --- | --- |
| 28 April A74 candidate | 142, 164, 191 s | 161, 165, 239 s | S16 later by 48 s |
| 29 April known A6 | 155, 178, 278 s | 111, 178, 258 s | S17 earlier by 44 s |

**Neither target passed for any family.** Small fractions of successful shifted trials have no bearing on the failed target decisions. The intended family had the highest full waveform correlation at all three sites in each case.

A [post-test check](sensitivity.csv) found a broad range of plausible splits. At the expected split the April 28 S16 contrast was 95.3% of its maximum, and the April 29 S17 contrast was 97.7%. The strict timing prediction failed even for a known event. We therefore cannot confirm either candidate's source with this timing method.

[Station times and scores](rises.csv) · [Shifted controls and decisions](controls.csv)

## Reproduction

Run `python3.12 -I check.py` here to check the protocol hashes and replay the recorded decisions. For waveform reproduction, first populate the [five-site caches](../README.md#reproduction), including both short-period target tapes, and use the sibling short-period decoder scripts.

~~~sh
uv run --python 3.12 edges.py --check
uv run --python 3.12 timing.py --check
uv run --python 3.12 rise.py --check
~~~
