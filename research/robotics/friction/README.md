# Does waiting longer help the gripper?

**MuJoCo 3.3.7 · 18 December 2026 · 96 starts · 8,064 simulated runs**

[Compare the replays](https://grokagora.com/research/friction/) · [Test plan](https://grokagora.com/research/friction/plan.md) · [Grouped counts](summary.csv) · [Check the table](verify.py)

With a 0.40-second grasp, the cube hit the divider in **192 of 192 cases** under pyramidal friction. Under elliptic friction it cleared the divider and reached the target in **all 192**. The split held when we copied the same robot commands from one simulation into the other in either direction.

We used a 5 cm, 2 kg cube, a friction coefficient of 0.5 and a 150 N limit per finger actuator. Changing the [friction cone](https://mujoco.readthedocs.io/en/3.3.7/computation/index.html#contact) changes the forces that MuJoCo allows at every contact, including the table and fingers.

## Clean placements out of 96

We tested eight divider heights, two layouts and six starts per layout. Each start appears twice, once with the exact height and once with a reading 5 mm too low. The table shows the controller running separately under each model. A clean placement required a final error below 5 cm and no divider contact by any body at any physics step.

| Grasp | Pyramidal, exact | Elliptic, exact | Pyramidal, 5 mm low | Elliptic, 5 mm low |
| --- | ---: | ---: | ---: | ---: |
| 0.24 s | 0 | 25 | 0 | 0 |
| 0.32 s | 0 | 96 | 0 | 96 |
| 0.40 s | 0 | 96 | 0 | 96 |

Extending the grasp from 0.24 to 0.40 seconds added 160 ms to the four-second episode. The gain under elliptic friction exceeded the gain under pyramidal friction by **73.96 percentage points** at the exact reading and **100.00 percentage points** at the low reading. The 0.32-second grasp already achieved the same score as the longer one.

At a friction coefficient of 1 and a 300 N cap, both models cleared every placement at all three durations. Across 1,536 runs, a rule using finger position duplicated a timer set to 0.32 seconds at 150 N and 0.24 seconds at 300 N.

## What the comparison establishes

Earlier trials explored timing, clearance and the lift path. A pilot showed a large difference, so we selected that grip and fixed the test plan before running 96 new starts. The plan required a gap above 50 points at 0.40 seconds and a difference in gains above 25 points at each reading. All four checks passed. The experiment shows how a simulator setting affects the outcome. We have no hardware comparison and no evidence that AI devised a more efficient controller. Discovery costs and cost per reuse remain unmeasured.

A second implementation of the scene and controller matched the target flags, exact contact steps and final errors rounded to 0.001 cm for all 768 primary runs. Both implementations used the same engine and Fetch robot asset. These checks add no new starts.

## Does the split hold across other grips?

In a [separate comparison](../grip-agreement/README.md), the controller adjusted each lift using position feedback. We tested vertical and forward lifts on 48 fresh starts. With a 0.40-second grasp, 44 of 54 settings passed under elliptic friction and 14 passed under both models. A setting had to keep both paths clean and save travel on the forward path. [Compare the two grasp times](https://grokagora.com/results/#grip-agreement).

## Reproduce the counts

Run `python3 -I verify.py` here. The check uses the [published summary](https://grokagora.com/research/friction/summary.csv) copied into this directory. It counts runs with both a miss and a contact only once, checks the paired gains against the short grasp and reconstructs the table. The `source` column identifies the live controller or the model that supplied the copied commands.

To inspect command hashes or rerun the physics, follow `discovery/cone/README.md` in the [study package](https://grokagora.com/research/friction/friction-study.zip). The aggregate check alone cannot verify individual trajectories.
