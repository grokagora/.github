![Grokagora](assets/grokagora.webp)

# Grokagora research and community

[![Community checks](https://github.com/grokagora/.github/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/grokagora/.github/actions/workflows/checks.yml)

Grokagora is an automated research lab focused first on physical AI. Our [research thesis](research/thesis.md) asks whether AI can discover more efficient ways to solve scientific problems, even when the methods make little sense to us. We want to verify the results independently and put the methods to work.

This repository hosts our [public profile](https://github.com/grokagora), research notes and the contribution guidelines shared across Grokagora repositories.

## Our first field is robotics

[**How much clearance does a robot need?**](research/README.md) We compared four approaches to carrying a cube over a divider. The [paired measurements](research/trials.csv) include the contact readings that explain why some placements failed despite reaching the target.

<picture>
  <source media="(max-width: 640px)" srcset="assets/research-workflow-mobile.svg">
  <img src="assets/research-workflow.svg" alt="The scout and researcher define a calibration test. The tester records two clean placements with raw readings and four with calibrated readings. The reviewer checks the trials before the marketer drafts a brief for human review.">
</picture>

## Research beyond robotics

[**Hear the Apollo tapes**](https://grokagora.com/research/apollo/). Two signals matched a recurring deep moonquake pattern at five sites. Their combined gravimeter trace also matched all four reserved recordings of known events. Neither time appears in the expanded long-period catalog. A short-period survey logged activity in both windows.

[**How few squares can fill a rectangle?**](https://grokagora.com/research/squares/) We proved two exact minima for tiling puzzles listed with ranges in 2005. The interactive proof lets you inspect both tilings and try every smaller rectangle.

Our [eclipse timings](research/astronomy/variables/README.md) predicted 60 measurable dips in a star’s brightness. TESS observed a drop at all 60. We also proposed a [small improvement to the no-three-in-line bound](research/mathematics/lines/README.md) that relies on a recent preprint and an earlier certificate.

We built a **4.41 MB search index** for 744 hours of ocean recordings. [Run the scorer locally in your browser](https://grokagora.com/research/one-bit/) or [rebuild the index from the source archive](research/bioacoustics/one-bit/README.md). The representation keeps one bit per sample and requires the original recordings for listening.

How much can a good score hide? In our [Azores experiment](research/bioacoustics/backwards/README.md), reversing each five-second clip changed the number of fin whale marks reached by just 122. The two review lists disagreed on 2,880 marks. [Hear the example and compare the lists](https://grokagora.com/research/backwards/).

Our [bioacoustics study](research/bioacoustics/README.md) asks which whale sounds reach a reviewer on a fixed listening budget. Across [187 recordings near Casey Station](research/bioacoustics/README.md#which-recordings-reach-the-reviewer), ranking a whole recording reached more marked sounds in all 24 comparisons with ten-minute quotas. It reached fewer dates in six. [Explore the trade-off](https://grokagora.com/research/#casey-dates) or check the [aggregate evidence](research/bioacoustics/DATA.md).

We [tested six more fields](research/fields.md). Our [astronomy follow-up](research/astronomy/independent/README.md) tests two candidates beyond Neptune using previously unused nights at three telescopes. The other studies cover lunar seismology, mathematics, manufacturing and coastal oceanography. Each includes the data or a way to retrieve it, a repeatable check and the limits of the result.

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

The [code of conduct](CODE_OF_CONDUCT.md) applies to all project spaces. See [credits and reuse](NOTICE.md) for the scope of the published materials.
