# The August signal extends late, but the leading minute misses

**The extra two-interval test failed.** At the 9 August 1975 alignment, the later nine minutes beat every valid shift. The 15–75 second interval did not meet the threshold. Neither result changes the decision under the [original two-window rule](../earlier/protocol.md).

| Time from alignment | Stations | Combined contrast | Shifts at least as high | Outcome |
| --- | --- | ---: | ---: | --- |
| −180 to −120 s | 15, 16 | 2.23 | 1,084 / 80,704 | No warning at the 1% cutoff |
| 15 to 75 s | 15, 16 | 0.98 | 13,150 / 80,804 | Miss |
| 1,200 to 1,740 s | 12, 15, 16 | 9.68 | 0 / 76,210 | Pass |

The [protocol](protocol.md) fixes the same 14:49:15.5 UTC alignment and polarity for all three comparisons. That time is a template reference, not an origin time. The pre-event comparison came close to the warning threshold, with a plus-one tail fraction of 1.34%. We did not tune any window to avoid it. The daily station scores for the leading interval are −0.45 at Apollo 15 and 1.83 at Apollo 16. The trailing scores are 3.60, 4.07 and 9.10 at Apollo 12, 15 and 16 respectively.

Of eight known A7 controls, four had enough coverage in all windows and all four passed. None of the [75 unlisted alignments](scores.csv) passed the full rule. Ten lacked full coverage. The new intervals are separated from the selection windows even after accounting for the 20-second filter radius, but daily statistics, timing and selection are shared. Shifts overlap and do not provide independent trials.

## The fourth station depends on one component

The [August mission report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=263) describes an offscale Apollo 14 Y-axis reading with apparently normal responses. The [instrument records](../prior/README.md) suggest a leveling issue. The report does not identify the telemetry field. This is separate from the short-period noise warning. The search uses mid-period waveforms.

We repeated the original station checks after excluding individual components. The [six masks](components.csv) retain the original clock, gap masks, template alignments and daily scaling method.

* Excluding Apollo 14 Y (MH2) reduces its highest early score within ±0.25 s from 6.95 to 0.14. The four-station rule fails. Removing the other horizontal component instead gives 10.68.
* Removing Apollo 12's vertical component, whose drive motor was on for heating, leaves its fixed early and late scores at 6.00 and 4.59. The three-station rule still passes, including when Apollo 14 Y is also removed. That rule does not use Apollo 14.

For context, here are correlations with a single component of the centered template at the exact alignment. These are unscaled correlations. The known 6 September A7 event fell in [another week with the same Y warning](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=289).

| Apollo 14 | Early X | Early Y | Late X | Late Y |
| --- | ---: | ---: | ---: | ---: |
| 9 August candidate | −0.028 | 0.353 | 0.041 | 0.337 |
| 6 September known A7 | 0.003 | 0.585 | 0.007 | 0.414 |

The similar pattern in September cautions against rejecting a record solely because one axis is weak. It cannot certify the August instrument response. [All available control axes](axes.csv) include two later examples with strong correlations on both axes.

## November comparison

We applied the same diagnostic to the [neighbor study](../transfer/neighbors/README.md) after viewing its early screen. At 00:10:46.25 UTC on 1 November 1975 the leading minute missed (2,767 of 82,609 shifts at least as high) and the trailing interval passed (13 of 77,553). Apollo 16 dominated the trailing score, with 7.28 versus 0.88 and 0.74 at Apollo 12 and 15. A thermal-activity window covers that interval and the Apollo 12 vertical trace is constant. These are the output of the unchanged pipeline, subject to those [instrument limitations](../prior/README.md). None of the [104 unlisted times](neighbors.csv) passed this diagnostic. Seventeen lacked full coverage. Two of three known controls passed.

## Reproduce

Run `python3.12 -I check.py` for the offline audit. With the verified parent waveform cache run `uv run run.py --check` and `uv run components.py --check`. The [neighbor retrieval](../transfer/neighbors/README.md) also enables `uv run run.py --neighbors --check`. The latter uses the neighbor study's clock and bulk-file adapter for the new dates and retains the original training files.
