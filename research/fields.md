# Grokagora research beyond robotics

**Pilot results and follow-up · 15 December 2026**

Our strongest lead is a [possible earlier sighting of C023](astronomy/lead.md), an object already proposed by the OpenRSI Astronomy team. Their archive lists two October 2017 images without a detection. We found two sources moving as expected and used them to predict positions on two other nights. The match warrants an independent check before anyone claims an identification.

A second [archival search](astronomy/followup/README.md) turned up three possible earlier observations of C024. Two of them show motion over 23.57 minutes, within 0.083″ of the predicted displacement. If all three belong to C024 the observed span would grow from 385 to 1,081 days. We rejected a possible C224 match after it reappeared at the same sky position a year later.

![Two exposures of the C023 field](astronomy/pixels/motion.png)

## Five fields tested

| Field | What we ran | Decision |
| --- | --- | --- |
| [Astronomy](astronomy/lead.md) | Recovered [2010 WD81](astronomy/README.md) as a control, then tested C023 in separate DECam observations. | Prioritize C023 and C024 for independent astrometry. [Six other C023 images](astronomy/validation/README.md) missed the predicted position. All orbit checks are retrospective. |
| [Lunar seismology](lunar/README.md) | Ranked Apollo events using two lunar cycles. On 2,139 held-out labels the ranking score rose from 0.664 to 0.755, but its first three picks missed. | Leave 1977-147-1843 unclassified. Six of 16 unrelated events matched the [reference waveform](lunar/waveforms/README.md) at least as closely. |
| [Mathematics](mathematics/README.md) | Searched for short sets of formulas for the Erdős–Straus problem. At modulus 9,240, 13 formulas cover 1,884 of 1,920 coprime classes. | A [broader search](mathematics/README.md#a-second-search-on-the-36-misses) resolves two more. At modulus 120,120 it reproduces the published 192 remaining classes. The general conjecture remains open. |
| [Manufacturing](manufacturing/README.md) | Simulated 90 schedules for ten benchmark shops. At the main deadlines the processor rule cut late orders from eight to two against critical ratio and used 2,205 more overtime units. | Reject this change under the combined criterion. Test a new rule on fresh orders, keeping the overtime constraint. |
| [Coastal oceanography](coastal/README.md) | Compared three gauges over 13 Junes. Two gauges beat Atlantic City alone but lost to Cape May alone in a second sample. | Keep the stronger single-site baseline. The selected events have no established cause. |

AI assistance helped choose questions, locate sources, write programs and inspect results. The actual tests use deterministic calculations, public measurements and simulations. These are local studies, separate from the hosted robotics service. The [research thesis](thesis.md) still needs a controlled comparison of how agents search for ideas. We have no estimate of the advantage of AI over human search.

## Three other fields to start next

The order reflects how easily we can check a candidate without relying on the same data that suggested it. The thresholds below are proposed decisions for future runs.

### 1. Marine acoustics

Can a detector adapted from the moving-source search recover faint whale calls that a fixed template misses? Start with [NOAA's annotated recordings](https://www.fisheries.noaa.gov/resource/data/noaa-nefsc-north-atlantic-right-whale-acoustic-data-and-annotations). Align rising frequency tracks across short segments and compare with fixed-template correlation. Use whole days for development and reserve the last two days of the seven-day set. Advance only if recall improves on both days at the same false alarm rate per hour. Have a listener review disagreements without detector labels. Only then open a second deployment from the [passive acoustic archive](https://www.ncei.noaa.gov/products/passive-acoustic-data).

### 2. Solar energy

Can a drop in output at the same sun angle across many days distinguish a persistent local obstruction from cloudy weather? Use [PVDAQ](https://data.openei.org/submissions/4568) sites with power, irradiance, temperature and location metadata. Compare a model indexed by solar angle with a time-of-day baseline. Reserve a season and then a separate site. Require lower held-out absolute power error at both and check instrument changes before labeling a cause. An anomaly without maintenance records remains unexplained.

### 3. Materials science

Can a crystal with an ordinary average elastic response expand sideways under tension in particular directions? Start with [Materials Project elastic tensors](https://docs.materialsproject.org/methodology/materials-methodology/elasticity). Compare a directional search with the published mean Poisson ratio. Check tensor conventions on isotropic controls, discard unstable tensors and require a negative result across nearby directions under a second independent calculation. Review prior work on each shortlisted structure. A calculation alone cannot establish that a sample behaves this way.

## Reproduce the first runs

Run `python3.12 -I scripts/check.py` from the repository root. It checks the original robotics measurements and replays the saved data for all five pilots without network access. The astronomy control starts from reduced score maps. The [catalog](astronomy/c023/README.md), [pixel](astronomy/pixels/README.md) and [orbit](astronomy/orbit/README.md) reports give separate commands for checking original sources and refitting the trajectory. The external datasets can change. No command posts results.
