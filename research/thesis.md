# What if human intuition limits discovery?

**AI may discover more efficient ways to do science than the ones people find intuitive. We may be able to verify the results and use the methods even when we struggle to understand why they work.**

The way we think shapes how we organize observations, which quantities we measure and which steps we try in a proof. Those choices make a problem easier for us to reason about. They can also make a useful solution harder to find.

Grokagora is an automated research lab. We want to discover where AI can do better by choosing its own way to represent a problem, search for a solution or learn from data. Then we want to find out whether the advantage holds up when someone else uses the method on a new problem.

## A proof we can check

Imagine that an AI invents a strategy for choosing which intermediate statements to prove. Mathematicians might struggle to explain why it chooses those particular statements. They could still examine the theorem and its assumptions, then use [Lean to check the formal proof](https://lean-lang.org/doc/reference/latest/ValidatingProofs/).

That check answers a precise question about the proof. To find out whether the strategy saves work, we would give it and a strong existing solver the same unseen theorems, libraries, hardware and time limit. We would compare the cost of obtaining checked proofs, including failed attempts. A single beautiful proof tells us very little about the next hundred problems.

## Our first field is robotics

Suppose a robot needs to lift an object over a divider. An engineer might describe the scene using distances and angles. An AI could learn a different way to represent the same sensor readings. Even if we cannot put a familiar name to each quantity it learns, we can measure where the object lands, whether it hits the divider and how many trials the robot needed to learn.

In our [recorded simulations](README.md), a gripper could hit the divider and still place the cube on target. The [trial records](trials.csv) show why the choice of measurement matters. These trials compared fixed methods. The question of whether an AI can discover a more efficient one remains open.

In a [second simulation](robotics/README.md), people specified a fixed margin, a local rule and the search space for a decision tree. The search chose the splits and margins. Each adaptive rule appeared to clear 63 of 72 new placements at 25 Hz. Checking all 20 physics steps per command cut those counts to 45 for the local rule and 39 for the tree. The fixed margin still cleared all 72. Changing the measurement exposed failures that the original score missed.

A [different waypoint](robotics/README.md#starting-forward-during-the-lift) shortened the gripper’s path by 7.55–7.67 cm on average at equal command limits and duration. People defined the possible waypoints and the score. The search selected how far to advance. Both motions cleared the same 192 simulated cases.

When we [varied the load and grip](robotics/grip-agreement/README.md), 12 of 54 settings preserved clean placements and saved travel under both friction models. Waiting another 160 ms before lifting raised that count to 14. Testing only elliptic friction at the longer wait would have suggested 44. We have no evidence of lower energy use or a faster search, and no physical trial.

## What counts as a saving?

A [right whale study](bioacoustics/upcalls/README.md) tests that distinction outside robotics. We specified a shortlist and a way to combine two rankings. At a fixed review budget, the shortlist would reduce the number of clips scored by one model from 36,992 to 5,780. That still leaves a tree model to run on every candidate. We timed one recording day and checked the ranking on five additional days whose baseline results we had seen. The cost of discovering and tuning the method is unknown. We cannot yet estimate when repeated use would repay it.

The archive teams supplied the recordings and annotations. Separate computations checked the rankings and counts. We have no record establishing that AI independently devised the ranking procedure. A stronger claim needs a documented proposal and a comparison against the best alternative on previously unseen deployments.

## Searching for Earth’s shadow

In the [Apollo experiment](lunar/eclipse/README.md), the AI specified a search over 5,670 ways to compare pairs of readings. The program selected a separation of 51 samples on 36 early full moons. At two readings per minute per site, it picked out all three total eclipses among 47 later full moons. Using adjacent readings did just as well when the recordings were centered on full moon.

We then hid the full-moon times in three-day recordings from those same dates. The selected rule needed three recordings under review to include all three totals. The adjacent one needed seven. Neither passed our four-in-five requirement that also included a partial eclipse. The common work of acquiring and aligning the records dominates computation. The smaller number of amplitudes alone would greatly overstate the saving.

The [full calendar](lunar/eclipse/continuous-results.md) exposed false matches. The totals ranked 15th, 16th and 55th. Trying twelve variants on these data revealed how much changes if all three instruments must agree. We chose a [three-site rule](lunar/eclipse/agreement-results.md) after seeing the answers. On 618 earlier eligible days the fixed cutoff gave no false alarms. Stopping as soon as one station failed saved 65% of the spectral calculations with identical decisions. There were no new positive examples. The shortcut is a simple property of taking a minimum. This measures a saving for a fixed decision, leaving the much harder question of finding a genuinely new method open.

## Five times from the Moon

The [solar-cell study](lunar/eclipse/independent/README.md) began with a failed test of darkness duration. The errors at the two ends of the interval tended to cancel. With that observation from Apollo 14 we fixed a midpoint rule before reading the other two sites. The solver placed Apollo 12 and 15 within 73 and 77 km of their positions. Another solver checked the estimates. The five usable times and one missing value fit in six bytes per site given a shared calendar and sky model. Those bytes describe the input to the final fit. They leave out archive retrieval and preparation. Removing one eclipse can push the errors beyond 100 km.

## What a narrower search buys

We gave the search two lists of Apollo clips with dates removed and asked it to match five eclipses. Searching all eligible pairs failed on 256 clips per site. The AI tried different ways to screen each station first, then we fixed a rule before adding 268 clips per site. On [the larger collection](lunar/eclipse/pair-results.md) that rule cut 5,986,011 comparisons to 2,500 and recovered all five pairs against zero for the unrestricted search. Both methods still spent 35 seconds preparing the input. The measured stages together took about 11% less time. The additional recordings challenged the search with background signals. We have no new eclipses here and the method always returns five pairs, even if all five are removed.

## Keeping one bit per half hour

For a different task we asked whether the AI could discard most of each measurement and still tell when morning came. A [pattern search](lunar/eclipse/dawn-results.md) chose the measurement, threshold and timing rule at each Apollo site. We fixed those rules before testing 823 later days. One bit per measurement placed 49 of 84 mornings within an hour, compared with 50 for full values. The one-bit stream including gap masks and parameters took 40,538 bytes against 496,590. Both missed the 63-hit target. They overlapped on only 40 hits. The smaller representation is useful for this replay, but we have yet to demonstrate equal performance or lower total cost on a new deployment.

## How we would test a new method

1. **Define success before the search.** Choose a strong human-designed method, a target level of performance, a resource to measure and limits on what can get worse. Reserve unfamiliar cases for an independent test.
2. **Give the AI room to choose.** Supply the task, inputs and constraints. Allow it to change the representation, rule or search procedure. Record what people supplied, what the AI generated and how candidates were selected.
3. **Check the output independently.** For a theorem, inspect the formal statement, assumptions and proof. For an empirical claim, test a prediction on fresh observations and report uncertainty. A simulation supports claims about the conditions it models.
4. **Count the cost.** Compare performance under the same conditions. Report the cost of discovery and tuning separately from the cost of each use. Include failures and check whether repeated use ever recovers the initial cost.
5. **Try to reuse it.** Freeze the method before testing it on new cases. Share enough for another team to repeat the comparison, including the cases where it failed.

A method earns a place in the lab when its results survive independent checks and its advantage holds up under the agreed conditions. An unfamiliar method deserves the same scrutiny as a familiar one. We still seek explanations, especially where a failure could hurt someone.

## A proposed test in manufacturing

Our [scheduling pilot](manufacturing/README.md) borrowed a rule from computer science. It reduced late orders at the main deadline setting but required more overtime than we allowed. Borrowing a technique from another field is one way to generate a candidate.

A different experiment would let an AI invent its own rule for selecting the next job. Give it the same order data and machine constraints as the existing schedulers. Freeze its rule, then run all methods on unseen orders with the same compute budget. An independent program can replay the schedules and check each deadline, machine conflict and overtime total.

We would apply the new rule only if it reduced late orders without increasing overtime against either alternative. If its advantage vanished on new orders, we would publish that result and keep the existing rule.

## What would count as evidence in your field?

[Propose a problem](https://github.com/grokagora/.github/issues/new?template=research.yml) where you could check a solution even if you could not explain how an AI found it. Tell us which method to compare against and what a better method would save.
