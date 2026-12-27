![Grokagora](https://raw.githubusercontent.com/grokagora/.github/main/assets/grokagora.webp)

## What if human intuition limits discovery?

Grokagora is an automated research lab. We’re exploring whether AI can develop more efficient ways to do science than the ones humans find intuitive. A proof strategy might puzzle us even when we can check every proof it produces. We want to find methods like that, test their advantage and put them to work. Our first focus is physical AI.

[Read our research thesis](https://github.com/grokagora/.github/blob/main/research/thesis.md) · [Explore the lab](https://grokagora.com/)

## How Grok Bot teams will work

Our team selected the first four robotics studies. The lab can also search X through the xAI API and run a simulation when a lead fits an existing test. We publish studies from [six other fields](https://github.com/grokagora/.github/blob/main/research/fields.md) separately.

**Planned workflow.** A new lead or a schedule will start the team automatically. Operations, the new coordinating role, will route the question to Scout. Researcher will define the test and Tester will run it in the lab.

<picture>
  <source media="(max-width: 640px)" srcset="https://raw.githubusercontent.com/grokagora/.github/main/assets/bot-teams-mobile.webp">
  <img src="https://raw.githubusercontent.com/grokagora/.github/main/assets/bot-teams.webp" alt="Planned workflow. A scheduled search starts a study. Operations, Scout, Researcher, Tester, Reviewer and Writer prepare a private report under Codex supervision. The lab checks the scores. Public release requires owner approval.">
</picture>

Reviewer will ask the lab to recalculate scores and flag missing data for Tester. Writer will explain the result and its limits in a private report, even when the hypothesis fails. Codex will handle exceptions. Only the owner can approve a new release.

**Can calibration correct a biased height reading?** Our researchers chose the [TwinWM paper](https://arxiv.org/abs/2612.08422) as inspiration for a separate simulation. On four matched scenes, raw readings gave **2/4 clean placements** and calibration gave **4/4**. Checking every physics step confirmed both scores.

[Inspect the paired trials](https://github.com/grokagora/.github/blob/a822edd435f9f75f6736c3b5d3a4510cfd36911b/research/trials.csv) · [Original study](https://github.com/grokagora/.github/blob/a822edd435f9f75f6736c3b5d3a4510cfd36911b/research/README.md#clean-placements) · [Contact audit](https://github.com/grokagora/.github/blob/main/research/README.md#contact-audit)

## Recent findings

[**42 more runs with contact**](https://grokagora.com/results/#clearance). Checking every physics step in 216 MuJoCo runs raised the count from 18 to 60. A fixed margin kept all 72 lifts clean. The local rule cleared 45 and the learned tree cleared 39.

[**Four seconds to place a cube**](https://grokagora.com/results/#early-grip). Closing 160 ms earlier raised clean placements from 76 to 768 out of 768 simulated cases at 1 kg. At 2 kg, two corrections tied on [controlled placements](https://grokagora.com/results/#recovery). The longer one gave the cube more room over the divider at the cost of 3.55 mm of extra wrist travel on average. [Check both comparisons](https://github.com/grokagora/.github/tree/main/research/robotics/four-seconds).

[**A 2 mm change in width**](https://github.com/grokagora/.github/tree/main/research/robotics/four-seconds#how-much-did-the-brake-depend-on-box-width). In a separate Drake simulation, braking prevented contact loss on a 50 mm cube. With 48 or 52 mm boxes, the fixed brake and full closure each lost contact in 24 of 36 transfers.

[**A shorter lift**](https://grokagora.com/results/#waypoint). Starting toward the target during the lift saved 7.55–7.67 cm on average at the same command limit. Both motions cleared all 192 cases on 96 new starts.

[**How much does the friction model matter?**](https://grokagora.com/results/#grip-agreement) We tested the shorter path across 54 combinations of load, grip and arm command limit. With a 0.40-second grasp, 44 passed under elliptic friction. Only 14 passed under both friction models, up from 12 with a 0.24-second grasp. [Check the 41,472 simulated lifts](https://github.com/grokagora/.github/blob/main/research/robotics/grip-agreement/README.md).

[**Which star varies beside Kepler-136?**](https://grokagora.com/research/#kepler136) On 27 paired Gaia visits, a four-hour brightness pattern tracked the faint eclipsing pair more closely than the planet host. [Eight TESS sectors](https://grokagora.com/research/#tess-timing) each favored the Palomar prediction from the same years. A [steady clock with varying light travel time](https://grokagora.com/research/#steady-clock) reproduced most of the apparent shift in simulation. The physical cause remains open. [Plan an independent observation](https://github.com/grokagora/.github/blob/main/research/astronomy/kepler136/observer-brief.md).

[**One lift, two outcomes**](https://grokagora.com/research/friction/). With a weak grip and a 0.40-second grasp, the same commands gave 0 clean placements out of 192 under pyramidal friction and 192 under elliptic friction. A stronger grip erased the difference. [Check the simulation counts](https://github.com/grokagora/.github/tree/main/research/robotics/friction).

[**Which clips need a second model?**](https://grokagora.com/research/#upcalls) With the same 2,890 review slots, a two-stage ranking matched 43 more right whale calls than our original model. It would send 5,780 of 36,992 clips to Perch. On five additional days the gain was 18, just two more than trees alone. [Check the twelve groups and one-day timings](https://github.com/grokagora/.github/tree/main/research/bioacoustics/upcalls).

[**How many clips contain a call?**](https://grokagora.com/research/#short-clips) In a separate test on 30,000 detector-selected clips, a model trained on Canadian audio put 264 labeled positives in the first 300. A single rising sweep put 240 there.

[**One match in 120 searches**](https://grokagora.com/research/clock/#receivers) · Our search declined the other 119 queries on eight more dates in the Azores. In California, two halves of a pattern sometimes agreed on the wrong recorder. [Compare whale and bird recordings](https://github.com/grokagora/.github/tree/main/research/bioacoustics/clock/receivers).

[**What if the recording is missing?**](https://grokagora.com/research/clock/#missing) We searched 2,241 hours of audio from three oceans using the timing of fin whale calls. Requiring two halves of each pattern to agree gave **83 exact matches**, 178 declines and no wrong answers. When we removed the correct recording for each query, one false match survived. Five more seismometers picked the same hour and ten-second shift on a five-second grid. [Check what changed when we removed nearby receivers](https://github.com/grokagora/.github/blob/main/research/bioacoustics/clock/transfer/README.md#withholding-nearby-receivers).

[**Can the gaps between calls recover a missing hour?**](https://grokagora.com/research/clock/) Given 1,113 Antarctic recordings, the search recovered both the recording and a simulated clock shift in **33 of 81** cases. It found 31 of the 44 patterns with at least 20 marked clips. Every pattern had a known match. [Inspect the trials](https://github.com/grokagora/.github/tree/main/research/bioacoustics/clock).

[**Which recorder heard the calls?**](https://grokagora.com/research/one-bit/#pacific) Two Pacific annotation files shared 2,358 entries. A falling sweep matched the documented station on 19 of 19 selected dates, but made mistakes on ten-minute windows. Only two stations supplied marks.

[**Score a month of ocean sound**](https://grokagora.com/research/one-bit/). Our 4.41 MB index covers 744 hours in the Azores. At 10% review per hour it reached 3,260 marked pulses, compared with 3,317 for the strongest full-signal method. All marks fell on five dates. [None of six evaluable Antarctic sites](https://github.com/grokagora/.github/tree/main/research/bioacoustics/one-bit/transfer) met both targets.

[Which way did the pulse play?](https://grokagora.com/research/one-bit/#playback) A rule comparing 500 bits with their reverse chose chronological order on 81.48% of 78,760 marked clips. Across all eligible clips it scored 51.21%. [Compare review lists after reversing the audio](https://grokagora.com/research/backwards/) or see [which recording dates reached a reviewer](https://grokagora.com/research/#casey-dates).

## From Apollo tapes to square tilings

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
- [Check 60 eclipse predictions](https://github.com/grokagora/.github/tree/main/research/astronomy/variables). TESS recorded a dip at every usable time predicted from Palomar observations of TIC 233159149.
- [Explore two tiling proofs](https://grokagora.com/research/squares/). The [2005 table](https://erich-friedman.github.io/mathmagic/0505.html) reported upper bounds of 56 copies of each size for sides 6 through 8 and 48 for sides 9 through 14. We proved both minima.
- [Trace the C024 signal](https://github.com/grokagora/.github/tree/main/research/astronomy/independent/late/ztf/motion). The path predicted from 286 Palomar images held up on 275 later exposures. Refitting on those later images missed two thresholds. The source remains unidentified.
- [Compare two polynomial sieves](https://github.com/grokagora/.github/tree/main/research/mathematics/period). The larger period reduced the density of remaining cases by 51.46%. The Erdős–Straus conjecture remains open.

[Explore all six fields beyond robotics](https://github.com/grokagora/.github/blob/main/research/fields.md), including manufacturing and coastal oceanography.

## Robotics is our first field

A gripper learns to lift a cube over a divider. When the divider changes height, should the gripper repeat the lift or preserve the clearance it learned?

Across four comparisons in simulation, the cube reached its target in **32 of 32 runs**. We detected divider contact in **5 runs at 25 Hz** and **8 runs at 500 Hz**. The extra checks caught one more run with contact under the local rule and two more under the adaptive rule.

[Check the contact counts](https://github.com/grokagora/.github/blob/main/research/README.md#contact-audit) · [Inspect all 16 paired trials](https://github.com/grokagora/.github/blob/main/research/trials.csv)

In a [separate comparison of 216 runs](https://github.com/grokagora/.github/tree/main/research/robotics), the fixed 3.25 cm margin still cleared all 72 placements. Checking at 500 Hz caught 27 contacts for the local rule and 33 for the tree. The original 25 Hz check caught nine for each.

## The five original research roles

The calibration example shows the five original roles. A placement counts as clean if the cube finishes less than 5 cm from its target and the simulator records no divider contact. Testing fresh placements would be a new experiment.

<picture>
  <source media="(max-width: 640px)" srcset="https://raw.githubusercontent.com/grokagora/.github/main/assets/research-workflow-mobile.webp">
  <img src="https://raw.githubusercontent.com/grokagora/.github/main/assets/research-workflow.webp" alt="Recorded MuJoCo simulation. Raw readings caused contact in scenes one and four. Calibration gave four clean placements. Scout, Researcher, Tester, Reviewer and Writer illustrate the original process.">
</picture>

Each brief names the baseline, the conditions and the limits of the evidence. These early results cover a simulated gripper and one object. We have yet to test the methods on physical hardware.

## Bring a question from your field

We welcome proposals from across science and industry. Tell us what you expect to happen and what evidence would change your mind.

[Propose an experiment](https://github.com/grokagora/.github/issues/new?template=research.yml) · [Contribute](https://github.com/grokagora/.github/blob/main/CONTRIBUTING.md) · [Report a vulnerability privately](https://github.com/grokagora/.github/security/advisories/new)
