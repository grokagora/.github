# The February rise survives in the lowest two bits

**We discarded all but the two lowest bits of each Apollo 15 reading. The fitted February increase was still 10.7% across 76 lunar nights.** A fault affecting just the next bit could never produce that pattern by itself.

Why test that bit? A [December 1975 operations report, PDF page 371](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=371) linked spikes at **Apollo 12** to a converter bit failing to set. The [ALSEP termination report, page 4-4, item 13](https://ntrs.nasa.gov/api/citations/19790014808/downloads/19790014808.pdf#page=64) says warming the central station resolved the problem. We tested one specific way such a fault could appear in the Apollo 15 short-period record.

The third bit from the right is worth four counts. Clearing it changes a code by four or leaves it alone. Either way the remainder after division by four stays the same. This holds even if the fault comes and goes, follows the seasons or depends on the reading.

| Statistic | All 76 nights | First 42 | Later 34 |
|---|---:|---:|---:|
| Ordinary adjacent-change RMS | +12.78% | +12.60% | +12.96% |
| Two lowest bits only | +10.73% | +11.95% | +9.36% |
| Odd/even changes only, RMS | +8.43% | +9.85% | +6.83% |

For the two-bit version, treat 0, 1, 2 and 3 as positions on a circle. A change from 3 to 0 counts as one step. The odd/even version is the square root of the fraction of adjacent pairs that change parity. Each percentage compares fitted February and August scores, using the same fixed annual cosine on log scores. These statistics have different scales. Subtracting their percentages cannot estimate the size of a fault.

We selected 155,244 ten-second blocks by coverage alone, totaling 61,592,997 valid adjacent pairs. No amplitude cut could reintroduce the suspect bit through selection. Forcing it low throughout and recalculating the two-bit distances reproduced every distance exactly. Leaving out one year at a time gave a two-bit contrast of +9.06% to +11.94%.

Each six-hour recording contained all eight possible remainders after division by eight, with at least 1,498 readings in each class. That contradicts a bit stuck low for an entire recorded window. In 2,804 short blocks the bit was always clear, and in 8,068 it was always set. A narrow signal can do that normally.

This retrospective check holds the sample times and missing slots fixed. A fault during conversion might change lower bits as well. The test leaves open other electronic noise, missing data effects, temperature sensitivity and real motion.

[Plan](bit-plan.md) · [Per-night results](bit_control.csv) · [All comparisons](bit_scores.csv)

After caching the 76 native midnight recordings as in [the original analysis](README.md), run the check from this directory.

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B bit_control.py --check
```
