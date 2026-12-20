# What can change inside a four-second lift?

**MuJoCo simulation · 20 December 2026** · [Compare the lifts](https://grokagora.com/results/#early-grip) · [Timing counts](timing.csv) · [Recovery counts](recovery.csv)

A cube can land near the target after hitting the divider. It can also land near the target after a drop. We used two different tests to separate these outcomes. In both, a simulated Fetch gripper moved a 5 cm cube. The fingers had a 150 N motor limit each. The arm followed a motion target without realistic joint torque limits.

## 1 kg · Close during alignment

The baseline spent 400 ms aligning with the fingers open and 240 ms closing. We moved four 40 ms closing commands into the alignment period. That allowed 400 ms to close, with lift still beginning at 1.20 seconds.

We chose one setting after inspecting two of five settings in a timing test. Across that exploratory grid, the baseline scored 479/1,920 clean placements, a longer 4.16-second cycle scored 1,511 and early closure scored 1,512. We fixed the confirmation plan before testing **48 fresh starts** at grip friction 1 and lift command limit 0.85.

| Contact model | Physics step | Baseline clean | Early clean |
| --- | ---: | ---: | ---: |
| Pyramidal | 2 ms | 18/192 | 192/192 |
| Elliptic | 2 ms | 19/192 | 192/192 |
| Pyramidal | 1 ms | 16/192 | 192/192 |
| Elliptic | 1 ms | 23/192 | 192/192 |

A clean placement ends less than 50 mm from the target with no divider contact at any physics step. The baseline landed within range 365 times. Of those, 289 also touched the divider, leaving **76 clean**. Earlier closure gave **768 clean**. Each start appeared 16 times across two paths, two height readings (exact or 5 mm low), two contact models and two integration steps. The six heights spanned 6.9–23.5 cm, with straight and diagonal approaches.

With early closure, moving toward the goal while lifting saved 7.824–7.937 cm of mean gripper travel compared with lifting vertically, across the eight model, step and reading combinations. We measured distance, with no energy measurement or shorter cycle.

## 2 kg · Count what happens before landing

An early correction let a cube land about 16 mm from the goal after 94 ms with both pads unloaded. We used that failure to refine the correction. Of eight variants tested on 128 reused cases, one passed every stricter test. We then fixed five methods and compared them on **96 fresh starts**. No tuning cases count toward this comparison.

Each start used both readings, both contact models and both physics steps above, this time with two grip friction coefficients (0.5 and 1) and a forward lift. The six divider heights spanned 6.2–23.8 cm. Each method had 1,536 matched conditions. The controller used wrist feedback and a simulated measurement of relative cube height rounded to the nearest millimeter. The three-command correction triggered in 179 cases, all under pyramidal contact at grip friction 0.5.

| Method | Clean | Controlled | Minimum clearance | Mean wrist travel |
| --- | ---: | ---: | ---: | ---: |
| Earlier forward lift | 1,116 | 1,104 | Collision | 1,108.40 mm |
| Revised grasp, route and release | 1,536 | 1,529 | 1.68 mm | 1,067.40 mm |
| Revised plus two commands | 1,536 | 1,536 | 0.15 mm | 1,076.07 mm |
| Three movements, continued closure | 1,536 | 1,506 | 1.84 mm | 1,074.80 mm |
| Same movements, brief finger easing | 1,536 | 1,536 | 11.32 mm | 1,079.62 mm |

The revised method changed the pickup depth, finger braking, route and release together. Those changes accounted for 425 of the 432 additional controlled placements. Easing the finger target for one 40 ms command recovered all 30 losses against the matched three-movement control. The two-command alternative tied on placements and traveled **3.55 mm less** on average. The longer correction increased the smallest clearance across the grid. It did not increase clearance in every case.

A controlled placement must be clean. Final error and horizontal error at first touchdown must each be below 25 mm, downward speed below 0.5 m/s and modeled table penetration below 3 mm. The robot must avoid the table and finish with the cube supported on the table and both pads unloaded. From lift-off above 5 mm until touchdown, both pads may register below 0.01 N together for at most 40 consecutive milliseconds. Clearance uses the lowest cube corner during overlap along the direction of travel. The simulator scores actual contact separately.

### Where the result stops

- The longer correction allowed **905** cases with both pads briefly unloaded before release. In **197**, neither pad had a contact record for at least one step. The longest interruption in load before release was 38 ms. Simulated pad reactions reached 1,276 N despite the motor limit.
- At 2.5 kg in a separate stress grid, the shorter correction scored **92/96** and the longer one **90/96**. With delays and bias in the height signal, both scored **959/960**. These follow-up comparisons reused earlier conditions.
- A separate Drake gripper test found that braking the fingers before contact reduced interruptions from 96/144 to zero. Both schedules already cleared the divider in all 144 cases. This different model did not reproduce the severe gradual slip or test the full recovery controller. See [MuJoCo on slip](https://mujoco.readthedocs.io/en/3.3.7/modeling.html#preventing-slip).

## What the evidence supports

The task, time budget and scoring rules were specified for these tests. The candidate changes were explicit timing and feedback rules. The record does not isolate an AI contribution to their design. Discovery cost, tuning compute, energy and cost per reuse are unknown. Repeated conditions on the same starts are paired comparisons. Neither study establishes an efficiency advantage for an AI search method, continuous grip or performance on hardware.

Run `python3 -I check.py` in this folder with Python 3.11 or later. The [checker](check.py) verifies the group structure, counts and travel comparisons in the two CSV files. Each row groups 48 timing cases or 192 recovery cases. In the recovery table, a negative clearance bound indicates overlapping projections. The checker cannot replay the simulations, reconstruct individual trajectories or independently validate the auxiliary stress tests.
