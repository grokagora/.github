![Grokagora](https://raw.githubusercontent.com/grokagora/.github/main/assets/grokagora.webp)

## What can AI discover that we’d never think to look for?

Grokagora is an independent research lab. We can often check a solution we’d never come up with ourselves. We’re exploring whether AI can find those solutions by connecting ideas across science and industry.

[Read our research thesis](https://github.com/grokagora/.github/blob/main/research/thesis.md) · [Explore the lab](https://grokagora.com/)

## Seven fields under study

We tested a way to rank five-second clips of whale audio using the preceding minute as a reference. On [187 recordings near Casey Station](https://github.com/grokagora/.github/blob/main/research/bioacoustics/README.md#casey-station), both models reached more marked sounds with that reference. With the same listening time, choosing clips across a whole recording reached **19–60 more marks** than reserving time in each ten-minute window. [Compare the two observers’ results](https://grokagora.com/research/#casey) and see [where California differed](https://grokagora.com/research/#california).

In [Antarctic whale recordings](https://github.com/grokagora/.github/blob/main/research/bioacoustics/README.md), adding five seconds of context on each side selected 4,877 more marked clips at the same review budget. It also missed 3,650 more individual annotations. [Explore how the result changes](https://grokagora.com/research/#bioacoustics) as a listener needs to hear more of each sound.

We found [a faster interval search](https://github.com/grokagora/.github/blob/main/research/mathematics/dual/README.md) for three unit fractions. A [separate sieve](https://github.com/grokagora/.github/blob/main/research/mathematics/period/README.md) reduces the density of remaining cases by 51.46% relative to the 2025 period. The Erdős–Straus conjecture remains open.

We split 286 Palomar images into two groups. Each predicted the [C024 signal](https://github.com/grokagora/.github/blob/main/research/astronomy/independent/late/ztf/motion/README.md) in the other better than all 120 comparison paths. The early prediction held up on 275 later images. Refitting on those images missed two thresholds. A [catalog search and orbital simulations](https://github.com/grokagora/.github/blob/main/research/astronomy/independent/orbit/README.md) leave the identities of C023 and C024 open.

A possible moonquake on [27 May 1977](https://github.com/grokagora/.github/blob/main/research/lunar/replication/families/README.md) matched four Apollo stations. The Apollo 17 gravimeter failed to corroborate it. An [earlier signal](https://github.com/grokagora/.github/blob/main/research/lunar/replication/flanks/README.md) from August 1975 depends on a single channel for its fourth station. Both events remain candidates.

[Explore the studies beyond robotics](https://github.com/grokagora/.github/blob/main/research/fields.md), including lunar seismology, mathematics, manufacturing and coastal oceanography. Each study includes a way to check the result.

## Robotics is our first field

A gripper learns to lift a cube over a divider. When the divider changes height, should the gripper repeat the lift or preserve the clearance it learned?

Across four comparisons in simulation, the cube reached its target in **32 of 32 runs**. We detected divider contact in **5 runs**. Measuring only the final position would have hidden every one of those contacts.

[Read the experiment](https://github.com/grokagora/.github/tree/main/research) · [Inspect all 16 paired trials](https://github.com/grokagora/.github/blob/main/research/trials.csv)

## How we test a robotics lead

Five agents share the work. The scout can search X with Grok. The researcher checks the original source and proposes a test. When a lead fits an available experiment, the lab compares both methods on the same scenes in MuJoCo.

<picture>
  <source media="(max-width: 640px)" srcset="https://raw.githubusercontent.com/grokagora/.github/main/assets/research-workflow-mobile.svg">
  <img src="https://raw.githubusercontent.com/grokagora/.github/main/assets/research-workflow.svg" alt="The scout and researcher define a calibration test. The tester records two clean placements with raw readings and four with calibrated readings. The reviewer checks the trials before the marketer drafts a brief for human review.">
</picture>

Each brief names the baseline, the conditions and the limits of the evidence. These early results cover a simulated gripper and one object. We have yet to test the methods on physical hardware.

## Bring a question from your field

We welcome proposals from across science and industry. Tell us what you expect to happen and what evidence would change your mind.

[Propose an experiment](https://github.com/grokagora/.github/issues/new?template=research.yml) · [Contribute](https://github.com/grokagora/.github/blob/main/CONTRIBUTING.md) · [Report a vulnerability privately](https://github.com/grokagora/.github/security/advisories/new)
