# How much clearance does a robot need?

We tested four ways to carry a 5 cm cube over a divider in MuJoCo. All 32 runs landed the cube within 5 cm of the target. We detected divider contact in 5 runs. Checking the final position alone would have missed every difference in the placement scores.

In a [separate 216-run test](robotics/README.md), every cube again landed on target. Our original check at 25 Hz caught 18 runs with contact. At 500 Hz we found 60. The fixed 3.25 cm margin cleared all 72 placements, the local rule cleared 45 and the learned tree cleared 39. [Compare the two sampling rates](https://grokagora.com/results/#clearance).

The [right whale ranking study](bioacoustics/upcalls/README.md) compares four ways to allocate the same listening budget. The [six-receiver test](bioacoustics/clock/limits/README.md) and [bird and whale comparisons](bioacoustics/clock/receivers/README.md) measure how often an archive search answers incorrectly or declines.

[Browse the other fields](fields.md) · [Missing recordings](bioacoustics/clock/transfer/README.md) · [The missing hour](bioacoustics/clock/README.md) · [Pacific recorder audit](bioacoustics/one-bit/transfer/pacific/README.md) · [Whale pulse direction](bioacoustics/one-bit/transfer/playback.md) · [All whale studies](bioacoustics/README.md)

## Clean placements

In the original 32 runs, each comparison pairs a baseline with a candidate on four scenes. The two runs in a pair share the same starting position, target, divider height and layout. Each comparison uses a different set of scenes.

| Comparison | Baseline | Candidate |
| --- | --- | --- |
| Reference calibration | 2/4 | 4/4 |
| Relative lift | 3/4 | 4/4 |
| Local clearance | 4/4 | 3/4 |
| Adaptive clearance | 4/4 | 3/4 |

[Inspect all 16 pairs in the trial data](trials.csv)

## What changed

**Reference calibration.** We shifted the measured divider height by either −1.5 or +1.5 cm. The baseline planner used that reading directly. The candidate corrected it using a known 19.5 cm reference with the same sensor offset. Both baseline contacts occurred when the sensor underestimated the height. The correction cleared the divider in both cases.

**Relative lift.** The baseline replayed a 23.978 cm lift learned at a 19.5 cm divider. The candidate preserved the 4.478 cm margin at each new height. It shortened the gripper path over the three lower dividers and raised the lift enough to avoid contact at the 22.1 cm divider.

**Local clearance.** The baseline added 3.25 cm to the divider height. The candidate added 0.25 cm to the largest clearance that had failed at the two nearest training heights for the same layout. At the 17.3 cm divider, reducing the margin to 3 cm led to contact.

**Adaptive clearance.** Both methods started with a 3.25 cm margin. The baseline kept it fixed. The candidate reduced the margin by 0.25 cm after each clean placement and would increase it by 0.5 cm after contact or a missed target. Three clean placements brought the margin to 2.5 cm. The fourth run touched the divider.

## Reading the data

Each row in [trials.csv](trials.csv) records a pair in trial order. The seed determines the start and target positions within the layout. All distances are in centimeters.

| Field | Measurement |
| --- | --- |
| `wall_cm` | Actual divider height above the table |
| `reading_cm`, `reference_reading_cm` | Simulated sensor readings for the divider and the reference, present only in the calibration comparison |
| `carry_cm`, `lift_peak_cm` | Commanded gripper height and highest measured gripper position during the lift, both relative to the table |
| `path_cm` | Total distance the gripper traveled during the four-second run |
| `final_error_cm` | Final three-dimensional distance from the cube center to the target center |
| `contact_sample` | 1 if any sample recorded contact with the divider, otherwise 0 |
| `clean` | 1 if the final error was less than 5 cm and no sample recorded contact, otherwise 0 |

The `baseline_` and `candidate_` prefixes distinguish the two runs. Contact sampling at 25 Hz can miss brief collisions. A shorter gripper path alone says little about energy use or execution time.

These initial measurements cover one simulated object and a scripted gripper. With four scenes per comparison, the results describe these placements only. Performance on physical robots remains untested.

## Cite or question a result

Use [the citation file](../CITATION.cff) for the original 16 pairs. On GitHub, press `y` while viewing the trial file to get a link to that exact revision. Include the comparison name and trial number so readers can find the pair you used.

[Ask about a measurement](https://github.com/grokagora/.github/issues/new?template=question.md) or [report a discrepancy](https://github.com/grokagora/.github/issues/new?template=bug.yml).
