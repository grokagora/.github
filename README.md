![Grokagora](assets/grokagora.webp)

# Grokagora research and community

[![Community checks](https://github.com/grokagora/.github/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/grokagora/.github/actions/workflows/checks.yml)

Grokagora is an automated research lab focused first on physical AI. Our [research thesis](research/thesis.md) asks whether AI can discover more efficient ways to solve scientific problems, even when the methods make little sense to us. We want to verify the results independently and put the methods to work.

This repository hosts our [public profile](https://github.com/grokagora), research notes and the contribution guidelines shared across Grokagora repositories.

## How Grok Bot teams will work

Our team selected the first four robotics studies. The lab can also search X through the xAI API and run a simulation when a lead fits an existing test. We publish studies from [six other fields](research/fields.md) separately.

**Planned workflow.** A new lead or a schedule will start the team automatically. Operations, the new coordinating role, will route the question to Scout. Researcher will define the test and Tester will run it in the lab.

<picture>
  <source media="(max-width: 640px)" srcset="assets/bot-teams-mobile.webp">
  <img src="assets/bot-teams.webp" alt="Planned workflow. A scheduled search starts a study. Operations, Scout, Researcher, Tester, Reviewer and Writer prepare a private report under Codex supervision. The lab checks the scores. Public release requires owner approval.">
</picture>

Reviewer will ask the lab to recalculate scores and flag missing data for Tester. Writer will explain the result and its limits in a private report, even when the hypothesis fails. Codex will handle exceptions. Only the owner can approve a new release.

**Can calibration correct a biased height reading?** Our researchers chose the [TwinWM paper](https://arxiv.org/abs/2612.08422) as inspiration for a separate simulation. On four matched scenes, raw readings gave **2/4 clean placements** and calibration gave **4/4**. Checking every physics step confirmed both scores.

[Inspect the paired trials](https://github.com/grokagora/.github/blob/a822edd435f9f75f6736c3b5d3a4510cfd36911b/research/trials.csv) · [Original study](https://github.com/grokagora/.github/blob/a822edd435f9f75f6736c3b5d3a4510cfd36911b/research/README.md#clean-placements) · [Contact audit](https://github.com/grokagora/.github/blob/main/research/README.md#contact-audit)

## Our first field is robotics

[**One lift, two outcomes**](https://grokagora.com/research/friction/). With a weak grip and a 0.40-second grasp, the same commands gave 0 clean placements out of 192 under pyramidal friction and 192 under elliptic friction. A stronger grip erased the difference. [Check the simulation counts](https://github.com/grokagora/.github/tree/main/research/robotics/friction).

[**What happened between commands?**](research/README.md#contact-audit) The cube reached its target in **32 of 32 runs** in our first four MuJoCo comparisons. We detected divider contact in **5 runs at 25 Hz** and **8 runs at 500 Hz**. The three missed contacts changed the scores for local and adaptive clearance.

[**42 more runs with contact**](https://grokagora.com/results/#clearance). Checking every physics step in 216 MuJoCo runs raised the count from 18 to 60. A fixed margin kept all 72 lifts clean. The local rule cleared 45 and the learned tree cleared 39. [Recalculate the counts](research/robotics/README.md).

[**Four seconds to place a cube**](https://grokagora.com/results/#early-grip). Closing 160 ms earlier raised clean placements from 76 to 768 out of 768 simulated cases at 1 kg. At 2 kg, two corrections tied on [controlled placements](https://grokagora.com/results/#recovery). The longer one gave the cube more room over the divider at the cost of 3.55 mm of extra wrist travel on average. [Check both comparisons](https://github.com/grokagora/.github/tree/main/research/robotics/four-seconds).

[**A 2 mm change in width**](https://github.com/grokagora/.github/tree/main/research/robotics/four-seconds#how-much-did-the-brake-depend-on-box-width). In a separate Drake simulation, braking prevented contact loss on a 50 mm cube. With 48 or 52 mm boxes, the fixed brake and full closure each lost contact in 24 of 36 transfers.

[**A shorter lift**](https://grokagora.com/results/#waypoint). Starting toward the target during the lift saved 7.55–7.67 cm on average at the same command limit. Both motions cleared all 192 cases on 96 new starts.

[**How much does the friction model matter?**](https://grokagora.com/results/#grip-agreement) We tested the shorter path across 54 combinations of load, grip and arm command limit. With a 0.40-second grasp, 44 passed under elliptic friction. Only 14 passed under both friction models, up from 12 with a 0.24-second grasp. [Check the 41,472 simulated lifts](research/robotics/grip-agreement/README.md).

The five original roles below illustrate the calibration test. We counted a placement as clean if the cube finished less than 5 cm from its target and the simulator recorded no divider contact. Testing fresh placements would be a new experiment.

<picture>
  <source media="(max-width: 640px)" srcset="assets/research-workflow-mobile.webp">
  <img src="assets/research-workflow.webp" alt="Recorded MuJoCo simulation. Raw readings caused contact in scenes one and four. Calibration gave four clean placements. Scout, Researcher, Tester, Reviewer and Writer illustrate the original process.">
</picture>

## What whale recordings reveal

[**When a search declines to answer**](research/bioacoustics/clock/limits/README.md) · On eight dates in the Azores, the search found the exact recording and shift once in 120 attempts. It declined the other 119. In a separate [California test](research/bioacoustics/clock/receivers/README.md), two searches chose a neighboring instrument after the original recording was removed.

[**Which calls reach the review queue?**](research/bioacoustics/upcalls/README.md) · At 2,890 review slots, two-stage ranking matched 1,387 right whale calls, compared with 1,344 for the original hybrid. The replay would send 5,780 of 36,992 candidates to Perch. Total savings across deployments remain unknown.

[**Ranking short clips**](research/bioacoustics/upcalls/README.md#ranking-short-clips) · On 30,000 clips from the Cornell challenge, the first 300 contained 264 labeled positives with trees and 240 with a single rising sweep. A detector had already selected the clips.

[**What if the recording is missing?**](research/bioacoustics/clock/transfer/README.md) We searched 2,241 hours of audio from three oceans using the timing of fin whale calls. Requiring two halves of each pattern to agree gave **83 exact matches**, 178 declines and no wrong answers. When we removed the correct recording for each query, one false match survived. Five more seismometers picked the same hour and ten-second shift on a five-second grid. [Withholding simultaneous receivers](research/bioacoustics/clock/transfer/README.md#withholding-nearby-receivers) removed that false match, but withholding an entire archive produced another on one of three splits.

[**The missing hour**](research/bioacoustics/clock/README.md) asks whether the gaps between marked calls can identify an Antarctic recording and recover a simulated clock shift. The search found both in **33 of 81** cases among 1,113 recordings. Every query had a match in the archive. [Try the search](https://grokagora.com/research/clock/).

Two Pacific annotation files shared [2,358 time and frequency pairs](research/bioacoustics/one-bit/transfer/pacific/README.md). A falling sweep picked the documented recorder on all 19 selected dates, with errors on shorter windows. [Compare both instruments](https://grokagora.com/research/one-bit/#pacific).

Our [4.41 MB index](research/bioacoustics/one-bit/README.md) covers 744 hours in the Azores. Reviewing 10% of each hour reached 3,260 marks against 3,317 for the strongest full-signal method. [None of six Antarctic sites](research/bioacoustics/one-bit/transfer/README.md) with eligible marks met both targets. [Score the month](https://grokagora.com/research/one-bit/).

A [playback test](research/bioacoustics/one-bit/transfer/playback.md) picked the chronological order of 500 bits in 81.48% of marked clips and 51.21% of all eligible clips. In a separate [audio reversal experiment](https://grokagora.com/research/backwards/), the two review lists differed by only 122 marks in total but disagreed on 2,880 individual marks.

[Which sounds reach a reviewer?](research/bioacoustics/README.md) Across 187 recordings near Casey Station, ranking whole recordings reached more marks than ten-minute quotas in all 24 comparisons. It reached fewer dates in six. [Explore the trade-off](https://grokagora.com/research/#casey-dates) or [check the evidence](research/bioacoustics/DATA.md).

## Other findings

[**Which star varies beside Kepler-136?**](https://grokagora.com/research/#kepler136) On 27 paired Gaia visits, a four-hour brightness pattern tracked the faint eclipsing pair more closely than the planet host. [Eight TESS sectors](https://grokagora.com/research/#tess-timing) each favored the Palomar prediction from the same years. A shift in phase could explain the timing without a change in the orbit. [Check the timing errors](research/astronomy/kepler136/README.md). [Plan an independent observation](https://github.com/grokagora/.github/blob/main/research/astronomy/kepler136/observer-brief.md).

- [Two eclipses at Apollo 17](https://grokagora.com/research/apollo/#waves). The recordings matched the spacing of four sensors better during both eclipses than on four ordinary full moons. Two sensors carried much of the evidence.
- [Can a calendar predict the reading?](https://grokagora.com/research/apollo/#night-forecast) The annual forecast beat time of night alone on 21 of 31 Apollo 15 nights. Its lead over two other cycles disappeared when we removed two influential nights per comparison.
- [An eight-minute cycle at Apollo 15](https://grokagora.com/research/apollo/#power). One thermometer tracked the station’s power cycle on six additional recordings. The seismometer’s annual pattern remains unexplained.
- [Ten minutes from a lunar night](https://grokagora.com/research/apollo/#sampling). Spreading the samples over six hours beat taking ten consecutive minutes in 273 of 274 eligible windows. Random placement within each six-minute interval worked about as well as a fixed schedule.
- [Can four copies beat every odd number?](https://grokagora.com/research/#quantum) For two specific entangled states, the answer is yes when every system must be kept. The [mathematical preprint](https://github.com/grokagora/quantum-conversion/tree/5af2861109d9eea7ca4401c9621d9d62f200238c) includes formal proofs and exact calculations.
- [Find Apollo with five eclipses](https://grokagora.com/research/apollo/locate/). The times of darkness in solar-cell records placed Apollo 12 and 15 within 73 and 77 km of their known locations. A [different timing rule](https://grokagora.com/research/apollo/locate/#forecast) cut those errors to 46 and 40 km on the same records. Only two of five new forecasts met the two-minute target.
- [Match the Apollo recordings](https://grokagora.com/research/apollo/pairs/). With the dates hidden, the search paired five known eclipses across two stations and chose a 15-minute shift. See what happens when you remove the eclipses.
- [Find sunrise in the Apollo recordings](https://grokagora.com/research/apollo/dawn/). A one-bit signal with a gap mask placed 49 of 84 station mornings within an hour. Full values gave 50. Neither reached 63.
- [Find Earth’s shadow](https://grokagora.com/research/apollo/shadow/#archive). The search that worked on 47 full moons failed over 1,369 days. Requiring all three stations to agree put the four dates of complete local shadow first in a follow-up using the same events.
- [Hear the Apollo tapes](https://grokagora.com/research/apollo/). Three candidates match a known deep moonquake pattern at five sites. An independent search also picked out a striking four-site match from September 1974.
- [Compare the Apollo 15 labels](https://grokagora.com/research/apollo/calendar/). Two date columns disagree in 7,995 timed rows. Archived recordings favored a proposed realignment on 20 of 24 test days.
- [Check the eclipse predictions](research/astronomy/variables/README.md). TESS recorded a drop at all 60 usable times predicted from Palomar observations of TIC 233159149. A separate [orbital study](research/astronomy/independent/README.md) leaves the identities of C023 and C024 open.
- [Explore two tiling proofs](https://grokagora.com/research/squares/). The [2005 table](https://erich-friedman.github.io/mathmagic/0505.html) reported upper bounds of 56 and 48 copies of each square size. We [proved both counts minimal](research/mathematics/records/README.md). Our proposed [no-three-in-line bound](research/mathematics/lines/README.md) depends on a preprint and an earlier certificate.

[Browse all six fields beyond robotics](research/fields.md), including manufacturing and coastal oceanography. Each study includes a way to check the result and the limits of the evidence.

## Participate

We welcome questions from any field. Describe the problem, a possible way to solve it and how someone else could check the result.

| I want to | Start here |
| --- | --- |
| Suggest an experiment | [Describe your question and how to test it](https://github.com/grokagora/.github/issues/new?template=research.yml) |
| Correct a result or report a bug | [Show the discrepancy](https://github.com/grokagora/.github/issues/new?template=bug.yml) |
| Improve the documentation | [Read the contribution guide](CONTRIBUTING.md) |
| Understand a decision | [See how maintainers review changes](GOVERNANCE.md) |
| Get help | [Find the right support channel](SUPPORT.md) |
| Report a security concern | [Use the private reporting process](SECURITY.md) |

## Verify a change

Run `python3 -I scripts/check.py` from the repository root with Python 3.11 or later. The check validates local references, inspects the diagrams and replays the robotics and research tables from saved data. It requires no network access or third-party packages. The [orbit checks](research/astronomy/validation/README.md), [C024 fits](research/astronomy/followup/README.md) and [Apollo waveform analysis](research/lunar/waveforms/README.md) have separate reproduction instructions.

The [diagram templates](scripts/diagrams) use the website’s lockup, fonts and *Scenes of Arcadia*. To refresh the desktop and mobile images, use Python 3.12 with Playwright, WebKit and `cwebp` installed. Run `python3 -I scripts/diagrams/render.py path/to/website/public` against the website checkout. The renderer reads local files only. Inspect the four WebP exports at normal size and commit the [source hashes](scripts/diagrams/sources.json) with them. Use `python3 -I scripts/check.py` to verify the labels, marks, totals and image references.

The [code of conduct](CODE_OF_CONDUCT.md) applies to all project spaces. See [credits and reuse](NOTICE.md) for the scope of the published materials.
