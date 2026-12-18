# Does learning the clearance improve a lift?

**MuJoCo · 16 December 2026 · 72 matched placements · 216 runs**

[Compare the results](https://grokagora.com/results/#clearance) · [Counts by height](clearance.csv) · [Check the table](verify.py) · [Earlier 32 runs](../README.md) · [Separate friction study](friction/README.md)

We kept the **fixed 3.25 cm margin**. All three rules put every cube within 5 cm of its target. Only the fixed rule cleared the divider on every placement. A small reduction in travel mattered only if the new rule preserved clean placements.

| Clearance rule | Clean placements | Placements with contact | Mean travel on the same 61 clean placements |
| --- | ---: | ---: | ---: |
| Fixed margin | 72/72 | 0 | 115.108 cm |
| Two nearest heights in the same layout | 63/72 | 9 | 114.919 cm |
| Learned decision tree | 63/72 | 9 | 114.846 cm |

The two adaptive rules each touched the divider on nine placements. They failed together on seven. At 19.2 cm the tree made contact on four of six placements, compared with two for the local rule. At 19.8 cm only the local rule made contact.

## How we chose the rules

We used 332 training runs and 68 calibration runs across 14 combinations of height and layout. The local rule looks at the two nearest training heights in the same layout and adds 0.25 cm to the largest clearance that failed there.

The search compared 116 decision trees. People set the available splits, scoring rule and minimum margin. The tree with the lowest average margin satisfying the training constraints selected these four ranges.

| Divider height | Extra clearance |
| --- | ---: |
| Up to 9.5 cm | 3.25 cm |
| Above 9.5 through 16 cm | 3.00 cm |
| Above 16 through 19.5 cm | 2.75 cm |
| Above 19.5 cm | 3.25 cm |

We fixed the tree before evaluation. Each of 12 new heights had two layouts and three starts per layout. Every rule received the same inputs for each placement, including the exact height. The heights and starts were separate from training. This test is also separate from the [three leaderboard benchmarks](https://grokagora.com/results/#leaderboard) and the [fixed lift challenge](https://grokagora.com/results/replicate/#heights).

## Check the comparison

Run `python3 -I verify.py` in this directory. The CSV groups runs by height. A contact counts once per placement when the simulator detects contact at a sampled control tick. A clean run must also have a final error below 5 cm. The three distance columns sum gripper travel only over placements where all three rules succeeded. Divide each column total by **61**, the total number of jointly clean placements. The tree saved 0.262 cm on average on that subset.

The check recomputes the table from grouped measurements. It cannot replay the physics. Sampling can miss contacts between ticks, and these simulations say little about hardware, uncertain height measurements or energy consumption.
