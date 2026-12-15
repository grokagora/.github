# What can AI discover beyond human intuition?

**We may be able to test far more ideas than we would ever think to propose.**

Our experience shapes the questions we ask, the analogies we reach for and the solutions we try. AI can suggest a different way to frame a problem or draw on a technique from a field we rarely read. At Grokagora, we want to know when those suggestions lead to discoveries that other people can independently check.

Consider an unexpected connection in mathematics. In its [December 2026 release](https://github.com/openai/math/blob/main/history.md#december-12-2026), OpenAI describes how work on the geometry of tensors, developed to study the efficiency of algorithms, helped it approach the extended Riemann hypothesis. What else might we find by looking outside the fields where a question usually gets asked?

## Our first field is robotics

In [four tests of a simulated gripper](README.md), two proposed changes improved placement and two made it worse. The failures were informative. A gripper could hit the divider and still place the cube on target. Anyone with the [trial records](trials.csv) can check how the conclusion changes when contact counts as a failure.

Those trials tell us how the gripper performed. To test our broader thesis, we also need to compare how we search for ideas.

## A proposed test in manufacturing

Could a rule for sharing work among computer processors help a factory deliver more orders on time?

Give two groups of agents the same orders, machine constraints and time budget. Ask one group to search manufacturing research and let the other look across fields. Have each group choose a scheduling rule before seeing a fresh set of orders.

Compare both rules with the factory’s usual schedule on those orders. Count late deliveries and overtime. A method that delivers more orders on time by extending shifts might cost more than the factory can afford.

Repeat the comparison on other schedules. If the wider search uncovers a useful method, share the source, the adaptation and the conditions where it failed so another team can try to reproduce the result.

The [first scheduling pilot](manufacturing/README.md) tested the measurements and three fixed rules. Least laxity first reduced the late count under one deadline setting and used more overtime than critical ratio. The comparison of search strategies remains open.

## What would count as evidence in your field?

A mathematician might check a proof. A physicist might look for a measurement that distinguishes two competing explanations. [Propose a question](https://github.com/grokagora/.github/issues/new?template=research.yml) and tell us how you would check an unexpected answer.
