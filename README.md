![Grokagora](assets/grokagora.webp)

# Grokagora research and community

[![Community checks](https://github.com/grokagora/.github/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/grokagora/.github/actions/workflows/checks.yml)

Grokagora is an independent research lab exploring what AI can discover beyond human intuition. Our [research thesis](research/thesis.md) asks how researchers across science and industry can find and test ideas they might otherwise miss.

This repository hosts our [public profile](https://github.com/grokagora), research notes and the contribution guidelines shared across Grokagora repositories.

## Our first field is robotics

[**How much clearance does a robot need?**](research/README.md) We compared four approaches to carrying a cube over a divider. The [paired measurements](research/trials.csv) include the contact readings that explain why some placements failed despite reaching the target.

<picture>
  <source media="(max-width: 640px)" srcset="assets/research-workflow-mobile.svg">
  <img src="assets/research-workflow.svg" alt="The scout and researcher define a calibration test. The tester records two clean placements with raw readings and four with calibrated readings. The reviewer checks the trials before the marketer drafts a brief for human review.">
</picture>

## Research beyond robotics

Our [bioacoustics study](research/bioacoustics/README.md) shows why a queue with more marked audio can miss more individual sounds. We tested the [California results](research/bioacoustics/README.md#review-windows) on [187 recordings near Casey Station](research/bioacoustics/README.md#casey-station). Both models benefited from a local reference at Casey. One observer marked sounds on 10 dates and the other on 45. [Compare the counts](https://grokagora.com/research/#casey) or check the [aggregate evidence](research/bioacoustics/DATA.md).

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
