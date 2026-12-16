# Grokagora research beyond robotics

**Pilot results and follow-up · 16 December 2026**

**[Two A74 candidates](lunar/replication/five/README.md)** matched at five Apollo sites. The two gravimeter traces together also predicted the pattern in four separate A74 recordings. Short-period activity overlaps both candidates. [Compare the signals](https://grokagora.com/research/apollo/).

**[60 eclipse predictions](astronomy/variables/README.md)** from Palomar observations of TIC 233159149 held up in the TESS archive. Both surveys place the second eclipse about 24 minutes before midcycle.

**[Two square tilings](mathematics/records/README.md)** attain the minimum numbers of sets. We rule out smaller counts in both cases. Separately, we propose a [301-stage finish](mathematics/lines/README.md) for the no-three-in-line puzzle.

**[A month at sea, one bit at a time](bioacoustics/one-bit/README.md)** compresses a month of threshold comparisons to 4.41 MB. The index reached 3,260 marks against 3,317 for the strongest full-signal comparison on the October hydrophone data. [Score every clip in your browser](https://grokagora.com/research/one-bit/).

**[Whale calls in reverse](bioacoustics/backwards/README.md)** tests a detector on seven days of Azores hydrophone recordings. At 10% review, its original and reversed lists reached 4,024 and 3,902 marked pulses. They shared 2,523. [Compare four regions](https://grokagora.com/research/backwards/) or [run the comparison](bioacoustics/backwards/replay.py).

**[First Signal](bioacoustics/README.md)** compares review queues across seven Antarctic recording sites. Adding adjacent audio selected 4,877 more marked clips but reached 3,650 fewer annotations. On [five California recordings](bioacoustics/README.md#review-windows), comparing a clip with the previous minute helped boosted trees and hurt logistic regression at 10% review per file. In a separate [test at Casey Station](bioacoustics/README.md#casey-station), the same comparison helped both models under both review rules. Ranking across each recording reached more marks than ten-minute quotas in all 24 comparisons, but [covered fewer dates in six](bioacoustics/README.md#which-recordings-reach-the-reviewer).

**A [faster complete search](mathematics/dual/README.md)** uses a change of basis to decide the three-unit-fraction question for every prime up to a chosen limit. A [separate polynomial sieve](mathematics/period/README.md) reduces the density of remaining cases by 51.46% relative to the 2025 period.

**[C024 passed a prediction test](astronomy/independent/late/ztf/motion/README.md)** on 286 additional Palomar images. The fixed path carried forward to 275 later exposures passed. The test refitted within those later years fell short. The identity of the source remains open.

**A [candidate A22 match](lunar/replication/families/README.md)** on 27 May 1977 survived additional checks on vertical components. The Apollo 17 gravimeter missed it, despite detecting all five calibration events.

**A [candidate A7 moonquake](lunar/replication/README.md) passed both follow-up tests on 9 August 1975 data.** We found no entry within 30 minutes in the expanded catalog. The [four-station decision depends on Apollo 14 Y](lunar/replication/flanks/README.md). Without Apollo 14 all seven usable A7 references still beat 147 other recordings. No additional unlisted time passed the two-window test on 72 more dates.

**In mathematics we derived a [divisor test](mathematics/divisors/README.md)** for an infinite family of unit fraction identities. It gives counterexamples to a condition printed in a 2014 paper. We also [proved the eight-prime optimum](mathematics/extension/README.md) for a polynomial sieve. The conjecture itself remains open.

OpenRSI Astronomy reported [C024](astronomy/independent/README.md) as a candidate beyond Neptune. Two DECam measurements a day apart show motion within 0.056″ of the forecast. Two CFHT nights also passed. In a [further 17-night test](astronomy/independent/nights/README.md), six nights passed in 2018 and only one after 2020. We needed two later nights to establish repeated recovery. A separate [Palomar test](astronomy/independent/late/README.md) found signals in 2024 and 2026. The required 2024–2025 repeat failed. A [separate velocity and background check](astronomy/independent/nights/deblend/README.md) also fell short. A [paired position test](astronomy/independent/late/ztf/exchange/README.md) on 44 previously analyzed images favors the predicted displacement. Both C024 and C023 still need independent identification.

![C024 field in November 2020](astronomy/independent/c024/motion.png)

## Fields tested beyond robotics

| Field | What we ran | Decision |
| --- | --- | --- |
| [Bioacoustics](bioacoustics/README.md) | Ranked Antarctic whale audio, tested transfer to California and checked a separate alert archive in Cape Cod Bay. | Check both the model and the fraction of each mark covered. Test listener recognition at a new site. |
| [Astronomy](astronomy/independent/README.md) | Recovered [2010 WD81](astronomy/README.md) as a control, then tested the proposed C023 and C024 orbits on previously unused nights. | Prioritize C024. C023 passed a 31-frame motion test in 2023 and failed a separate October 2025 test. |
| [Lunar seismology](lunar/README.md) | Tested 57 times, then 75 more on 25 earlier days. | One of the 75 passed both tests. [9 August 1975](lunar/replication/README.md) is a candidate repeat from A7. The earlier A1 claim remains unresolved. |
| [Mathematics](mathematics/README.md) | Derived a [divisor criterion](mathematics/divisors/README.md) and tested all contenders for a [seven-prime sieve](mathematics/advance/README.md). | The first [eight primes above 3](mathematics/extension/README.md) uniquely maximize the mean gap for an eight-prime sieve. |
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
