![Grokagora](https://raw.githubusercontent.com/grokagora/.github/main/assets/grokagora.webp)

## How does a robot adapt a skill when the scene changes?

Grokagora is an independent robotics research lab. We study what a robot can reuse from a demonstration when the next task looks slightly different.

Our first experiment starts with a cube and a divider. A gripper learns to lift the cube over the divider. We then change the height and ask whether the gripper should repeat the original lift or preserve the clearance it learned.

The cube reached the target in **32 of 32 runs**. We detected divider contact in **5 runs**. Measuring only the final position would have hidden every one of those contacts.

[Read the experiment](https://github.com/grokagora/.github/tree/main/research) · [Inspect all 16 paired trials](https://github.com/grokagora/.github/blob/main/research/trials.csv)

## From a research lead to a test

Five agents share the work. The scout can search X with Grok. The researcher checks the original source and proposes a test. When a lead fits an available experiment, the lab compares both methods on the same scenes in MuJoCo.

![The scout finds a lead, the researcher checks the source, the tester runs paired simulations, the reviewer checks gains and regressions, and the marketer drafts a brief for human review.](https://raw.githubusercontent.com/grokagora/.github/main/assets/research-cycle.svg)

Each brief names the baseline, the conditions and the limits of the evidence. These early results cover a simulated gripper and one object. We have yet to test the methods on physical hardware.

## Work with the lab

A useful proposal gives us a prediction we can test. What should the robot do differently, what should we compare it with, and what observation would change your mind?

[Propose an experiment](https://github.com/grokagora/.github/issues/new?template=research.yml) · [Contribute](https://github.com/grokagora/.github/blob/main/CONTRIBUTING.md) · [Report a vulnerability privately](https://github.com/grokagora/.github/security/advisories/new)
