# Contributing to Grokagora

We welcome corrections, independent checks of published measurements, documentation improvements and proposals for experiments across science and industry. Robotics is our first field. Each repository can add instructions specific to its build or dataset.

## Choose a starting point

- **Correct a result.** Link to the exact file and revision. Identify the trial, explain the discrepancy and show how you calculated the expected value. Keep the original observation available for comparison.
- **Propose an experiment.** [Open a research proposal](https://github.com/grokagora/.github/issues/new?template=research.yml). Name the field, explain the problem and cite the source or observation that inspired your idea. Describe what the AI could choose for itself. Name the best method you know, what a better method would save and how someone else could check the result. Include an outcome that would count against your prediction.
- **Report a defect.** Include a small, reproducible example, the environment and the effect on users. Use the [security policy](https://github.com/grokagora/.github/blob/main/SECURITY.md) for sensitive reports.
- **Improve a page.** Small corrections can go straight to a pull request. Discuss larger changes in an issue before investing substantial work.

## Prepare a pull request

1. Fork the affected repository and create a branch from its default branch.
2. Keep the change focused. Explain why it matters and link to any relevant issue.
3. Run the checks listed in the repository README. For the community repository, run `python3 -I scripts/check.py` with Python 3.11 or later. Preview the Markdown on GitHub and include a screenshot if the layout changed.
4. Describe what you verified and what remains uncertain. Mark a work in progress as a draft.
5. Address questions in the review thread. A maintainer can merge when the checks pass and conversations are resolved.

## Reporting an experiment

Describe the question, assumptions and procedure in enough detail for someone else to repeat the test. For a simulation, include the software version, inputs, random seeds, units and scoring rule. When comparing two methods, run them under matched conditions. Include regressions, exceptions and unsuccessful attempts in the results. Explain how you chose test cases and whether any were used to tune the method.

Distinguish observations from interpretations. Label simulated results and state what remains untested. If a paper inspired a local experiment, explain how the design differs from the original study.

## Before sharing

Use only material you have the right to contribute. Attribute third-party work and identify its license. Remove credentials, private logs, personal identifiers, device metadata and unpublished data from files and screenshots. Ask about permissions before sharing material with unclear terms.

Everyone participating in the project follows our [code of conduct](https://github.com/grokagora/.github/blob/main/CODE_OF_CONDUCT.md). The [governance guide](https://github.com/grokagora/.github/blob/main/GOVERNANCE.md) describes how we make and revisit decisions.
