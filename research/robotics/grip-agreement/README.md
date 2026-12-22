# Which shorter lifts survive a change in friction model?

**MuJoCo 3.3.7 · Simulation on 20 December 2026** · [Compare the results](https://grokagora.com/results/#grip-agreement) · [Grouped counts](counts.csv) · [Check the arithmetic](check.py)

With 0.40 seconds to close the gripper, **44 of 54 settings** passed under elliptic friction. Only **14** also passed under pyramidal friction. The same two robot motions can lead to different decisions about which loads and grips to try next.

| Time to close | Both models | Pyramidal only | Elliptic only | Neither |
| --- | ---: | ---: | ---: | ---: |
| 0.24 s | 12 | 0 | 22 | 20 |
| 0.40 s | 14 | 0 | 30 | 10 |

Each row counts the same 54 mechanical settings. The 12 that passed both models at 0.24 seconds match the [earlier pyramidal study](../grip.csv) exactly. All 12 still passed at 0.40 seconds. The two additions used a 1 kg cube, grip friction 1 and a 150 N limit per finger, one at each arm command limit.

## What counted as a pass?

People specified a vertical lift and a family of forward waypoints. An [earlier search](../README.md#starting-forward-during-the-lift) selected a waypoint one quarter of the way to the target. We kept it fixed for this comparison. Both motions used feedback throughout the lift. The [command replay](../friction/README.md) asked a different question by holding the low-level commands fixed.

We specified the comparison before running the grid. For each friction model, grasp time and setting, we required both motions to place the cube less than 5 cm from the target without any body touching the divider. All 48 starts had to pass with an exact height reading and again with a reading 5 mm low. The forward motion also had to save at least 0.5 cm of mean gripper travel at **each** reading. We measured contact and travel every 2 ms.

- We crossed three cube masses (1, 2 and 4 kg), three grip friction values (0.25, 0.5 and 1), three actuator limits per finger (150 N, 300 N and no explicit cap) and two lift command limits (0.40 and 0.85). The command limits constrain translation in action units. They do not model arm torque limits.
- A simulated Fetch gripper carried a 5 cm cube. The lift targeted 40 mm above the reported divider height. We used six heights from 6.3 to 23.1 cm with four straight and four diagonal starts at each height.
- The 48 fresh starts recur throughout the test. The 54 settings × 2 models × 2 waits × 2 motions × 2 readings × 48 starts give **41,472 simulated lifts**. These are repeated comparisons on the same scenes.

## What the setting count misses

Across 20,736 matched pairs, both motions were clean in 12,041 and the forward path was shorter in all of them. Only the forward motion was clean in 784 pairs and only the vertical motion in 114. Both failed in 7,797. The forward motion had **more** runs with divider contact overall, 6,871 against 6,612. A target miss and a contact can occur in the same run.

The longer grasp increased the cycle from 4.00 to 4.16 seconds for both motions. A [separate test](../four-seconds/README.md) started closing earlier to keep the cycle at four seconds. The present comparison measures distance and placement reliability under two simulator models. It leaves energy use, search cost, compute cost per reuse and hardware performance unknown. It does not show that AI invented a more efficient method.

## How to verify the result

Run `python3 -I check.py` from this directory. The standard-library script checks all 432 groups and compares the passing settings with the original grid. Each row of [counts.csv](counts.csv) represents 48 pairs. A zero in `force_n` means no explicit cap. The column `under_mm` gives the amount by which the reading was low. The last column sums vertical minus forward travel in centimetres over pairs that were clean both ways. Only complete groups of 48 clean pairs qualify for the distance test.

A second implementation repeated two prespecified 2 kg settings at command limit 0.85. It tested grip friction 0.5 with a 150 N cap and friction 1 with a 300 N cap. Across 1,536 repeated lifts, placement flags, contact steps and final errors rounded to 0.001 cm agreed. The largest travel difference was 0.00005 cm. This check covers those two settings. The public table lets readers reproduce the aggregate comparison without rerunning the simulator.
