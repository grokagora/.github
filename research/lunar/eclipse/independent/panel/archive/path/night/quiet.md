# The February rise reaches the quiet end of the record

**The quietest part of the Apollo 15 record also varied with the calendar.** At lunar midnight the fitted February reading at the 10th percentile was 9.4% higher than August. Two Earth days earlier it was 8.4% higher. Two days later it was 9.1% higher.

[Plan](quiet-test.md) · [Window measurements](quiet.csv) · [All date splits and screens](quiet_scores.csv) · [Sampling experiment](sampling.md) · [Annual study](README.md)

## A few loud events would be a poor explanation

Apollo 15 left a short-period seismometer at Hadley. For 76 lunar nights we took six hours around local midnight and requested another six hours two Earth days before and after it. We ranked ten-second blocks by how much successive digital readings changed. The 10th percentile marks the quiet end, with nine tenths of the blocks above that level or tied.

After dropping blocks containing a change over eight counts, 70 nights had enough readings in all three windows. We fit the original [annual cosine](README.md) to the log of each statistic. Each entry below gives the fitted February change relative to August, evaluated half a cycle apart.

| Window | Quiet end | Median | Loud end | Ratio of loud to quiet |
| --- | ---: | ---: | ---: | ---: |
| Two days earlier | +8.4% | +9.6% | +9.4% | +1.0% |
| Lunar midnight | +9.4% | +11.2% | +8.5% | −0.8% |
| Two days later | +9.1% | +8.0% | +8.3% | −0.7% |

In the 30 matched nights from 1975–77 alone the quiet-end contrasts were +10.3%, +7.8% and +10.7%. All six signs pass the [specified check](quiet-test.md). There was more variation in size. The first eight matched nights had quiet-end contrasts from +22% to +33%, compared with +3% to +8% in the next 32. The dates come from a calendar search we already knew. Multiple windows from one night share conditions.

Without the eight-count screen, 73 nights qualify. The quiet contrasts remain +8.0%, +9.4% and +8.3%. The fitted loud end jumps as much as 79% at midnight. [Large steps in late recordings](spectrum.md) have a disproportionate effect on the loud end. Even when those steps are kept, they do not account for the rise at the quiet end.

**What this changes.** A handful of rare high-amplitude events cannot readily explain a similar rise across this much of the distribution. A changing background, frequent small events, or changes in the instrument's noise could all do it. A [converter check](mux.md) found a real odd/even effect during the heating fault. Removing the repeating pattern leaves a fitted 10.5% increase across 76 central windows. The [other vertical instrument](axes.md) still does not consistently corroborate a change in ground motion.

## How long do we need to listen?

The middle ten minutes alone gave inconsistent estimates. In 66 matched nights the median contrasts were −3.0%, +23.6% and +9.0%, from earliest to latest. That motivated the [test of spreading the samples](sampling.md) on new windows.

## Replay

The [script](quiet.py) uses the [same EarthScope retrieval and count calculation](raw.py) as the original study. Each input digest appears in the table. Reject blocks with fewer than 390 valid adjacent pairs or no variation. Require at least half the nominal blocks in each window and apply the calendar phase at the window center. Use nominal trace time within each six-hour file for the ten-minute cuts. Run from this directory. The first replay retrieves 152 additional six-hour files.

```sh
uv run --python 3.12 --with numpy==2.5.5 --with obspy==1.5.2 python -B quiet.py --check
```
