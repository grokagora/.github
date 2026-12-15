# Can processor scheduling reduce late orders?

**The rule reduced late orders at our main deadline but failed the overtime test.** We compared three ways of choosing the next order on ten simulated shop floors. To pass, least laxity first had to produce fewer late orders and no more overtime than either alternative in aggregate.

| Rule | Late orders out of 150 | Overtime in machine time units |
| --- | ---: | ---: |
| Earliest due date (EDD) | 7 | 6,275 |
| Critical ratio (CR) | 8 | 1,389 |
| Least laxity first (LLF) | 2 | 3,594 |

Compared with CR, LLF avoided six late orders at the cost of 2,205 extra machine time units. In shop `ta03` both rules met every deadline, but LLF used 552 overtime units and CR used zero.

## What changed when deadlines moved?

We set each deadline to twice the order’s total processing time, then checked tighter and looser deadlines on the same orders. We chose the factors, rules and pass condition before running the comparison.

- At **1.5×**, LLF delivered more orders late than EDD in all ten shops. On `ta01`, LLF missed 13 deadlines and used 104 overtime units. EDD missed 10 and used 61.
- At **2.5×**, all three met every deadline. CR needed 1,146 overtime units, LLF needed 3,645 and EDD needed 6,275.

[All 30 paired comparisons](trials.csv) reuse the same ten shops. The three deadlines per shop are dependent observations.

## How the simulation works

We regenerated the complete 15-order, 15-machine group `ta01`–`ta10` from the [published job-shop benchmark](https://doi.org/10.1016/0377-2217%2893%2990182-M) using the OR-Library `jobshop2` seeds in [run.py](run.py). The benchmark provides simulated routes and durations. We added deadlines and a regular-time cutoff of 1,440 benchmark units. Overtime sums each machine’s busy time past that cutoff, including partial operations. It measures equipment use. Labor costs remain unknown.

All orders are available at time zero and visits each machine once in a fixed sequence. An idle machine immediately picks a waiting order. EDD takes the earliest deadline. CR minimizes time until deadline divided by processing time remaining. LLF minimizes time until deadline minus processing time remaining. Ties go to the lower order index. Operations run to completion without setup time or interruptions. An order is late only if its final operation finishes after its deadline.

[Least laxity first](https://doi.org/10.1109/RTSS.2010.13) comes from real-time processor scheduling. Its counterpart, minimum slack time, already appears alongside EDD and CR in [manufacturing research](https://doi.org/10.1016/j.promfg.2020.02.051). This pilot compares fixed rules. The [proposed comparison of two agent search strategies](../thesis.md) still requires fresh orders and independent rule selection.

## Reproduce

From the repository root, run `python3.12 -I research/manufacturing/run.py --check`. The script checks a reference example and two hand-calculated schedules, then recomputes all 90 schedules and compares the CSV byte for byte. Omit `--check` to regenerate it. Tested offline with Python 3.12.13 and the standard library.
