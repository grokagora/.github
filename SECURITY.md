# Security policy

## Report a vulnerability

Use **Report a vulnerability** on the affected repository’s Security tab. If that option is unavailable, [submit a private report to Grokagora](https://github.com/grokagora/.github/security/advisories/new) or email [security@grokagora.com](mailto:security@grokagora.com). Include the affected repository in the subject.

Keep sensitive details out of public issues, discussions and pull requests. If a credential was exposed, revoke it first. Share a redacted reference so we can locate the incident.

## What helps us investigate

- The affected repository, URL, release or commit and the date of the observation.
- The intended behavior, the observed behavior and who might be affected.
- A minimal example using synthetic data and systems you control.
- Any mitigation you have already tried and a way to contact you privately.

We never need a password, access token, private key, wallet recovery phrase or unredacted user record. Stop if your test exposes someone else’s data. Avoid actions that could interrupt a service, move funds or operate physical equipment.

## Scope and support

We review reports about Grokagora repositories, published research artifacts, build workflows and services we operate. Examples include unauthorized changes to published measurements, unintended disclosure of private data and compromised release artifacts.

For this community repository, the current default branch is the supported version. Other repositories may publish their own support windows. If the problem affects an older revision, include it so we can check whether the issue persists. Report vulnerabilities in a third-party service directly to its operator.

## What happens next

A maintainer acknowledges the report through the private channel, checks the impact and works with the reporter on a fix or mitigation. We coordinate disclosure after affected users have a way to protect themselves. Public advisories describe the impact, affected versions and corrective action. We ask before crediting a reporter.

For an error in an experiment with no security impact, follow the [correction process](https://github.com/grokagora/.github/blob/main/CONTRIBUTING.md).
