# Grokagora research beyond robotics

**Pilot results and follow-up · Updated 22 December 2026**

Our [first 32 MuJoCo runs](README.md) recorded five divider contacts despite every cube landing on target. In [216 separate runs](robotics/README.md), a check at every physics step found 42 more runs with contact than the original check. The fixed margin cleared 72 of 72 placements, the local rule 45 and the tree 39. [Compare all three](https://grokagora.com/results/#clearance).

[**Four seconds to place a cube**](https://grokagora.com/results/#early-grip). Closing 160 ms earlier raised clean placements from 76 to 768 out of 768 simulated cases at 1 kg. At 2 kg, two corrections tied on [controlled placements](https://grokagora.com/results/#recovery). The longer one gave the cube more room over the divider at the cost of 3.55 mm of extra wrist travel on average. [Check both comparisons](https://github.com/grokagora/.github/tree/main/research/robotics/four-seconds).

[**A shorter lift**](https://grokagora.com/results/#waypoint). Starting toward the target during the lift saved 7.55–7.67 cm on average at the same command limit. Both motions cleared all 192 cases on 96 new starts.

[**How much does the friction model matter?**](https://grokagora.com/results/#grip-agreement) We tested the shorter path across 54 combinations of load, grip and arm command limit. With a 0.40-second grasp, 44 passed under elliptic friction. Only 14 passed under both friction models, up from 12 with a 0.24-second grasp. [Check the 41,472 simulated lifts](robotics/grip-agreement/README.md).

## Bioacoustics

[**When a search declines to answer**](bioacoustics/clock/limits/README.md) · On eight dates in the Azores, the search found the exact recording and shift once in 120 attempts. It declined the other 119. In a separate [California test](bioacoustics/clock/receivers/README.md), two searches chose a neighboring instrument after the original recording was removed.

[**Which calls reach the review queue?**](bioacoustics/upcalls/README.md) · At 2,890 review slots, two-stage ranking matched 1,387 right whale calls, compared with 1,344 for the original hybrid. The replay would send 5,780 of 36,992 candidates to Perch. Total savings across deployments remain unknown.

[**Ranking short clips**](bioacoustics/upcalls/README.md#ranking-short-clips) · On 30,000 clips from the Cornell challenge, the first 300 contained 264 labeled positives with trees and 240 with a single rising sweep. A detector had already selected the clips.

[**What if the recording is missing?**](bioacoustics/clock/transfer/README.md) We searched 2,241 hours of audio from three oceans using the timing of fin whale calls. Requiring two halves of each pattern to agree gave **83 exact matches**, 178 declines and no wrong answers. When we removed the correct recording for each query, one false match survived. Five more seismometers picked the same hour and ten-second shift on a five-second grid. [Withholding simultaneous receivers](bioacoustics/clock/transfer/README.md#withholding-nearby-receivers) removed that false match, but withholding an entire archive produced another on one of three splits.

**[The missing hour](bioacoustics/clock/README.md).** We removed recording names and shifted 81 lists of marked fin whale calls. We searched 1,113 Antarctic recordings and recovered both the recording and simulated shift in **33/81** cases. The search succeeded for 31 of 44 patterns with at least 20 marked clips and none of 23 with one to four. Every pattern had a known match. [Try all 81 searches](https://grokagora.com/research/clock/).

**[Pacific recorder audit](bioacoustics/one-bit/transfer/pacific/README.md).** Two files shared 2,358 time and frequency pairs. A falling sweep picked the documented station on 19/19 selected dates using either instrument. Four or five stations competed on each date. Only two supplied marks. [Ten-minute windows](https://grokagora.com/research/one-bit/#pacific) exposed errors on both instruments.

**[Playback direction](bioacoustics/one-bit/transfer/playback.md).** Comparing 500 bits with their reverse identified chronological order on 81.48% of 78,760 marked clips, against 51.21% across all eligible clips. A [separate check on reversed source audio](bioacoustics/one-bit/transfer/pacific/boundary-results.md) covered two of the six groups.

**[A month at sea, one bit at a time](bioacoustics/one-bit/README.md).** Our 4.41 MB index covers 744 hours in the Azores. Reviewing 10% of each hour reached 3,260 marks against 3,317 for the strongest full-signal method. With the same number of slots, [one monthly quota](bioacoustics/one-bit/transfer/pooled.md) reached 8,842. Only 80 hours had eligible marks. [Score every clip in your browser](https://grokagora.com/research/one-bit/).

**[Whale calls in reverse](bioacoustics/backwards/README.md)** tests a detector on seven days of Azores hydrophone recordings. At 10% review, its original and reversed lists reached 4,024 and 3,902 marked pulses. They shared 2,523. [Compare four regions](https://grokagora.com/research/backwards/) or [run the comparison](bioacoustics/backwards/replay.py).

**[First Signal](bioacoustics/README.md)** compares review queues across seven Antarctic recording sites. Adding adjacent audio selected 4,877 more marked clips but reached 3,650 fewer annotations. On [five California recordings](bioacoustics/README.md#review-windows), comparing a clip with the previous minute helped boosted trees and hurt logistic regression at 10% review per file. In a separate [test at Casey Station](bioacoustics/README.md#casey-station), the same comparison helped both models under both review rules. Ranking across each recording reached more marks than ten-minute quotas in all 24 comparisons, but [covered fewer dates in six](bioacoustics/README.md#which-recordings-reach-the-reviewer).

## Lunar seismology

**[Wave timing during two Apollo 17 eclipses](lunar/eclipse/independent/controls/waves.md).** Delays matched the sensor spacing better on the eclipse dates than on the days before and after. Cooling equipment remains a possible source.

**[Forecasting the Apollo 15 readings](lunar/eclipse/independent/controls/night.md).** A yearly pattern reduced error by 8.9% over time of night alone across 175 hours. Two other calendars came close. In a separate [test on 34 later nights](lunar/eclipse/independent/controls/night.md#did-simulated-soil-temperatures-help), adding a simulated soil temperature gradient made a calendar forecast worse.

**[Apollo 15’s power cycle](lunar/eclipse/independent/controls/README.md#the-eight-minute-cycle).** An eight-minute oscillation in the power monitor weakened sharply after 69 lunar midnights. The same temperature channel tracked it on six additional recordings. In a separate [test of core recovery](lunar/eclipse/independent/controls/README.md#a-stronger-comparison-for-the-core-recovery), none of 28 variants supported Grok’s prediction of a falling pitch.

**[Ten minutes from a lunar night](lunar/eclipse/independent/controls/README.md).** At Apollo 14 and 16 we compared two ways to sample a six-hour seismic record. Spreading 60 ten-second blocks over the window gave a smaller median error than taking ten consecutive minutes in 273 of 274 eligible windows. In individual trials, regular spacing beat a random block in each six-minute interval only 50.3% of the time. We processed the full recordings to score both methods. We measured no reduction in computing time or data transfers.

**[Finding Apollo with five eclipses](lunar/eclipse/independent/README.md)**. Using solar-cell timings and a shared sky model, we placed Apollo 12 and Apollo 15 within 73 and 77 km of their known locations. [Remove a date and see the estimate move](https://grokagora.com/research/apollo/locate/).

**[Do closer positions predict the next eclipse?](lunar/eclipse/independent/forecast.md)** A new rule improved the fit on the original dates. Three of five partial eclipse forecasts still missed by more than two minutes. The follow-up also checks two station visits, seasonal changes and gaps shared by three stations.

**[Five eclipses in 1,048 Apollo recordings](lunar/eclipse/pair-results.md)**. Screening the two stations separately reduced 5,986,011 comparisons to 2,500. Only the screened search recovered all five known pairs. [Try it with the dates hidden](https://grokagora.com/research/apollo/pairs/).

**[Sunrise on the Moon, bit by bit](lunar/eclipse/dawn-results.md)**. We kept one bit and a validity flag per half hour. On 823 later days, the search placed 49 of 84 station mornings within an hour. Full values gave 50. We required 63. [Run the search and inspect the ridge in an Apollo 15 photograph](https://grokagora.com/research/apollo/dawn/).

**[Earth’s shadow in the Apollo recordings](lunar/eclipse/README.md)**. A rule trained on 36 early full moons picked out all three total eclipses among 47 later ones. Across [all 1,369 days](lunar/eclipse/continuous-results.md), none ranked in the first ten. A [three-station follow-up](lunar/eclipse/agreement-results.md) put the four dates of complete shadow at all three sites first among 1,230 eligible days. We chose the method after seeing the answers. [Check both searches](https://grokagora.com/research/apollo/shadow/#archive).

**[A third A74 candidate](lunar/replication/five/short/README.md)** on 28 April 1977 passed checks at five Apollo sites. A [rise-time prediction](lunar/replication/five/physical/README.md) failed. [Listen to April and March](https://grokagora.com/research/apollo/).

In a separate [869-day search](lunar/replication/five/gap/README.md), two signals over 30 minutes from any expanded catalog start passed all three short-period tests and both long-period checks. The stronger one, 7 September 1974, matched a known A6 pattern at four sites.

**[Two dates in one row](lunar/replication/five/calendar/README.md)** appeared 7,995 times in the Apollo 15 short-period catalog. Our proposed label order agreed better with spectral evidence on 20 of 24 test days. [Inspect the recordings and compare both assignments](https://grokagora.com/research/apollo/calendar/).

**[Two A74 candidates](lunar/replication/five/README.md)** matched at five Apollo sites on 11 March 1976 and 28 May 1977. Their combined gravimeter trace matched four reserved A74 recordings at predicted times. Both candidates overlap published short-period activity. [Compare the signals](https://grokagora.com/research/apollo/).

**A [candidate A22 match](lunar/replication/families/README.md)** on 27 May 1977 survived additional checks on vertical components. The Apollo 17 gravimeter missed it, despite detecting all five calibration events.

**A [candidate A7 moonquake](lunar/replication/README.md) passed both follow-up tests on 9 August 1975 data.** We found no entry within 30 minutes in the expanded catalog. The [four-station decision depends on Apollo 14 Y](lunar/replication/flanks/README.md). Without Apollo 14 all seven usable A7 references still beat 147 other recordings. No additional unlisted time passed the two-window test on 72 more dates.

## Mathematics

**[Parity in quantum state conversion](mathematics/quantum/README.md).** For two specified states, four copies reach a root fidelity of 0.953041. Every odd input count has a ceiling of 0.942809, even when the target length can change. Both numbers are rounded. The model requires local unitary operations and keeps every system. We checked 36,672 pairs of lengths with exact arithmetic. This result concerns mathematical overlap. It makes no prediction about hardware speed.

**[Two square tilings](mathematics/records/README.md).** The [2005 table](https://erich-friedman.github.io/mathmagic/0505.html) reported upper bounds of 56 copies of each size for sides 6 through 8 and 48 for sides 9 through 14. Only the first entry linked to a tiling. We constructed a [tiling for the second](mathematics/records/nine.md) and proved both minima. [Try smaller rectangles](https://grokagora.com/research/squares/).

Our proposed [301-stage finish](mathematics/lines/README.md) for the no-three-in-line puzzle depends on a preprint and an earlier certificate. It awaits external review.

**A [faster complete search](mathematics/dual/README.md)** uses a change of basis to decide the three-unit-fraction question for every prime up to a chosen limit. A [separate polynomial sieve](mathematics/period/README.md) reduces the density of remaining cases by 51.46% relative to the 2025 period.

We derived a [divisor test](mathematics/divisors/README.md) for an infinite family of unit fraction identities. It gives counterexamples to a condition printed in a 2014 paper. We also [proved the eight-prime optimum](mathematics/extension/README.md) for a polynomial sieve. The Erdős–Straus conjecture remains open.

## Astronomy

[**Which star varies beside Kepler-136?**](https://grokagora.com/research/#kepler136) On 27 paired Gaia visits, a four-hour brightness pattern tracked the faint eclipsing pair more closely than the planet host. [Eight TESS sectors](https://grokagora.com/research/#tess-timing) each favored the Palomar prediction from the same years. A [steady clock with varying light travel time](https://grokagora.com/research/#steady-clock) reproduced most of the apparent shift in simulation. The physical cause remains open. [Check the timing errors](astronomy/kepler136/README.md). [Plan an independent observation](https://github.com/grokagora/.github/blob/main/research/astronomy/kepler136/observer-brief.md).

**[Eclipse predictions](astronomy/variables/README.md).** Using Palomar observations of TIC 233159149, we predicted when TESS would see its brightness drop. The archive showed dips at all 33 usable primary eclipses and all 27 secondary eclipses. Both surveys place the second eclipse about 24 minutes before midcycle.

**[C024 passed a prediction test](astronomy/independent/late/ztf/motion/README.md)** on 286 Palomar images. The same path also passed on 275 later exposures. Refitting on those later images missed two thresholds.

OpenRSI Astronomy reported [C024](astronomy/independent/README.md) as a candidate beyond Neptune. Two DECam measurements a day apart show motion within 0.056″ of the forecast. Two CFHT nights also passed. In a [further 17-night test](astronomy/independent/nights/README.md), six nights passed in 2018 and only one after 2020. We needed two later nights to establish repeated recovery. A separate [Palomar test](astronomy/independent/late/README.md) found signals in 2024 and 2026. The required 2024–2025 repeat failed. A [separate velocity and background check](astronomy/independent/nights/deblend/README.md) also fell short. A [paired position test](astronomy/independent/late/ztf/exchange/README.md) on 44 previously analyzed images favors the predicted displacement. Both C024 and C023 still need independent identification.

![C024 field in November 2020](astronomy/independent/c024/motion.png)

## Fields tested beyond robotics

| Field | What we ran | Decision |
| --- | --- | --- |
| [Bioacoustics](bioacoustics/README.md) | Tested the [one-bit search](bioacoustics/one-bit/transfer/README.md) at seven Antarctic sites. At 10% review per file, it reached 5,745 of 17,895 eligible marks. | None of six evaluable sites met both targets. Ross Sea had no eligible marks. |
| [Astronomy](astronomy/README.md) | Tested eclipse timings across telescopes and checked the proposed C023 and C024 orbits on previously unused nights. | The 60 timings held up for TIC 233159149. Both [orbital candidates](astronomy/independent/README.md) still need independent identification. |
| [Lunar seismology](lunar/README.md) | Checked three A74 signals at five Apollo sites and tested a new ordering of Apollo 15 labels. | The signals remain candidates. The earlier A1 claim remains unresolved. |
| [Mathematics](mathematics/README.md) | Proved two tiling minima and tested polynomial sieves for unit fractions. | The tiling bounds are exact. The [eight-prime optimum](mathematics/extension/README.md) applies to that sieve alone. |
| [Manufacturing](manufacturing/README.md) | Simulated 90 schedules for ten benchmark shops. At the main deadlines the processor rule cut late orders from eight to two against critical ratio and used 2,205 more overtime units. | Reject this change under the combined criterion. Test a new rule on fresh orders, keeping the overtime constraint. |
| [Coastal oceanography](coastal/README.md) | Compared three gauges over 13 Junes. Two gauges beat Atlantic City alone but lost to Cape May alone in a second sample. | Keep the stronger single-site baseline. The selected events have no established cause. |

AI assistance helped choose questions, locate sources, write programs and inspect results. The actual tests use deterministic calculations, public measurements and simulations. These are local studies, separate from the hosted robotics service. Testing our [research thesis](thesis.md) will require comparing methods that AI develops with strong human-designed alternatives under the same constraints. These studies leave that comparison open.

## Questions for follow-up

The order reflects how easily we can check a candidate without relying on the same data that suggested it. The thresholds below are proposed decisions for future runs.

### 1. Marine acoustics · A separate detector test

Can a detector adapted from the moving-source search recover faint whale calls that a fixed template misses? Start with [NOAA's annotated recordings](https://www.fisheries.noaa.gov/resource/data/noaa-nefsc-north-atlantic-right-whale-acoustic-data-and-annotations). Align rising frequency tracks across short segments and compare with fixed-template correlation. Use whole days for development and reserve the last two days of the seven-day set. Advance only if recall improves on both days at the same false alarm rate per hour. Have a listener review disagreements without detector labels. Only then open a second deployment from the [passive acoustic archive](https://www.ncei.noaa.gov/products/passive-acoustic-data).

### 2. Solar energy

Can a drop in output at the same sun angle across many days distinguish a persistent local obstruction from cloudy weather? Use [PVDAQ](https://data.openei.org/submissions/4568) sites with power, irradiance, temperature and location metadata. Compare a model indexed by solar angle with a time-of-day baseline. Reserve a season and then a separate site. Require lower held-out absolute power error at both and check instrument changes before labeling a cause. An anomaly without maintenance records remains unexplained.

### 3. Materials science

Can a crystal with an ordinary average elastic response expand sideways under tension in particular directions? Start with [Materials Project elastic tensors](https://docs.materialsproject.org/methodology/materials-methodology/elasticity). Compare a directional search with the published mean Poisson ratio. Check tensor conventions on isotropic controls, discard unstable tensors and require a negative result across nearby directions under a second independent calculation. Review prior work on each shortlisted structure. A calculation alone cannot establish that a sample behaves this way.

## Reproduce the first runs

Run `python3.12 -I scripts/check.py` from the repository root. It verifies the robotics measurements, replays the original pilots and checks the published bioacoustics aggregates offline. The astronomy control starts from reduced score maps. The [catalog](astronomy/c023/README.md), [pixel](astronomy/pixels/README.md) and [orbit](astronomy/orbit/README.md) reports give separate commands for checking original sources and refitting the trajectory. The external datasets can change. No command posts results.
