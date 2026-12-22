# Does learning the clearance improve a lift?

**MuJoCo · 16 December 2026 · Contact audit on 18 December · Updated 22 December 2026**

[Compare the results](https://grokagora.com/results/#clearance) · [Contact audit](contact-audit.csv) · [Original counts](clearance.csv) · [Check the tables](verify.py) · [Separate friction study](friction/README.md)

Our [four-second follow-up](four-seconds/README.md) tests when to close the fingers and how to score a placement after the cube slips.

**A check every 2 milliseconds found 42 more runs with contact.** We kept the fixed 3.25 cm margin. It cleared all 72 placements. The two adaptive rules hit the divider more often than our original measurements showed.

## Rechecking the same 216 runs

We tried three rules on the same 72 placements. All 216 runs put the cube within 5 cm of the target. A clean placement also required the simulator to detect no contact with the divider. Our original check sampled once per command, every 40 ms. Replaying all 20 physics steps per command reproduced the original flags, distances and final errors at the old sampling times.

| Clearance rule | Clean at 25 Hz | Clean at 500 Hz | Runs with contact at 500 Hz | Extra runs detected |
| --- | ---: | ---: | ---: | ---: |
| Fixed margin | 72/72 | 72/72 | 0 | 0 |
| Two nearest heights in the same layout | 63/72 | 45/72 | 27 | 18 |
| Learned decision tree | 63/72 | 39/72 | 33 | 24 |

The cube touched the divider in all 60 runs with contact. The two adaptive rules failed together on 24 placements, up from seven in the original sample. At 9.8 cm the old check detected no contact. The replay caught the tree hitting the divider on all six placements at that height.

A second implementation measured contact using the simulator’s native callbacks. It reproduced every contact step, contacting body and distance. Both measurements use the same simulator, robot model and controller. Even the finer check only observes discrete states.

### How the correction changes the distance comparison

We compare gripper travel only where all three rules finished cleanly at the stated sampling rate. The finer check changes both the set of placements and the intervals used to measure motion.

| Sample rate | Jointly clean | Fixed margin | Nearest heights | Learned tree |
| --- | ---: | ---: | ---: | ---: |
| 25 Hz | 61 | 115.108 cm | 114.919 cm | 114.846 cm |
| 500 Hz | 36 | 114.963 cm | 114.922 cm | 114.922 cm |

The tree’s mean saving was 0.262 cm on the original subset and 0.042 cm on the revised subset, using unrounded means. We required a shorter path to preserve clean placements. Neither adaptive rule met that condition.

## How we chose the rules

We used 332 training runs and 68 calibration runs across 14 combinations of height and layout. The local rule looks at the two nearest training heights in the same layout and adds 0.25 cm to the largest clearance that failed there.

People specified the inputs, permitted splits, constraints and score. A search evaluated 116 trees on the 14 combinations, or 1,624 rule evaluations. It chose the following tree to minimize mean clearance among those satisfying the training constraints. Each use takes two height comparisons and an addition. The fixed rule needs one addition.

| Divider height | Extra clearance |
| --- | ---: |
| Up to 9.5 cm | 3.25 cm |
| Above 9.5 through 16 cm | 3.00 cm |
| Above 16 through 19.5 cm | 2.75 cm |
| Above 19.5 cm | 3.25 cm |

We froze the tree before testing 12 new heights, each with two layouts and three starts per layout. Every rule received the same inputs, including the exact height. The heights and starts were separate from training. These 216 runs are distinct from the [216 trials in the fixed lift challenge](https://grokagora.com/results/replicate/#heights), the [earlier 32 runs](../README.md) and the [leaderboard benchmarks](https://grokagora.com/results/#leaderboard).

## Starting forward during the lift

Could the gripper take a shorter path while carrying the cube higher? We moved its lift target partway toward the destination. We kept the same four-second episode, the same 16 lift commands and the 500 Hz check. Travel sums the gripper’s three-dimensional displacements every 2 ms.

We specified five fractions from zero to one half in eighths and two margins, 37.5 and 40 mm. A 560-run pilot informed the choice of the second margin. The search repeated the pilot settings in a grid of 1,120 simulations using 56 earlier starts, two readings and ten combinations. Six combinations had at least one failure. Of the four survivors, the shortest mean path came from advancing **one quarter of the distance** with a **40 mm margin**. This rule computes a single waypoint without a search at each use.

On 192 new starts at five readings each, this rule and the vertical 40 mm lift both cleared 960 of 960 runs. A variant tuned separately for each layout failed on one start at all five readings. A replay at exact height exposed a trade-off. The forward motion raised mean peak lift speed from 0.947 to 1.501 m/s when the simulator limited each axis separately.

### A common command limit

We then capped the length of the three-dimensional lift command at 0.85 action units for both motions. We kept the 40 mm margin and tested **96 fresh starts** at eight new heights, each with an exact reading and a reading 5 mm low. The two readings reuse the same starts. We also ran both original motions without the shared cap, for 768 runs in total.

| Height reading | Clean pairs with the cap | Vertical travel | Forward travel | Mean saving | Mean peak lift speed, vertical / forward |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exact | 96/96 | 117.15 cm | 109.49 cm | 7.67 cm | 0.807 / 0.814 m/s |
| 5 mm low | 96/96 | 116.15 cm | 108.60 cm | 7.55 cm | 0.807 / 0.814 m/s |

All four variants cleared every case. The capped forward path was shorter in all 192 matched comparisons and beat the 0.5 cm threshold at each reading. Savings use unrounded distances. Equal command limits still allowed slightly different peak speeds.

### Where the advantage failed

We varied cube mass, grip friction, finger force and the command limit across 54 settings. Each reused 48 new starts at two readings. Only **12 of 54 settings** kept both motions clean throughout and saved at least 0.5 cm on average at each reading. Across 5,184 pairs, both motions cleared 1,834, only forward cleared 226, only vertical cleared 29 and both failed in 3,095. Forward motion touched the divider in 2,590 runs against 2,356 for vertical. A run can miss its target without touching the divider.

### Which settings passed under both friction models?

The original stress test used pyramidal friction. After a [fixed-command replay](friction/README.md) showed how much a weak grip depended on the friction model, we repeated all 54 settings on 48 fresh starts. This time the controller responded to the gripper’s position throughout each lift.

With a 0.24-second grasp, the same 12 settings passed under both models. Extending the grasp to 0.40 seconds raised that count to 14. Elliptic friction alone would have given 44 passes at the longer wait. [Compare the two models](https://grokagora.com/results/#grip-agreement) or [check the 41,472 simulated lifts](grip-agreement/README.md).

The extra wait lengthened the cycle from 4.00 to 4.16 seconds. In the [four-second timing test](four-seconds/README.md), we started closing the fingers earlier instead. The deployed controller stayed unchanged.

These simulations show a distance saving under specific conditions. People specified the motion family and the search selected parameters within it. Whether AI can invent a better method remains open. Total design and compute costs are unknown. Shorter paths do not establish lower energy use, faster completion or reliable operation on hardware.

## Check the comparison

Run `python3 -I verify.py` in this directory. The checker uses only the Python standard library.

- [Original counts and travel](clearance.csv) and [full-rate contact counts](contact-audit.csv) group the same placements by height. A run counts once even if it contacts the divider at several steps. Sum [full-rate travel by layout](travel.csv) before dividing by the 36 jointly clean placements.
- [Waypoint comparisons](waypoints.csv) group the two capped motions by height and reading. Divide path and peak speed totals by the number of pairs for that reading. A positive `under_mm` means the sensor read low.
- [Grip comparisons](grip.csv) cover 10,368 runs. A zero force setting means no explicit cap. Savings are summed over 48 starts and left blank when either motion failed at that reading.

These aggregates support a recount of the tables and the stress test. They cannot reconstruct trajectories, repeat the search or independently rerun the physics.
