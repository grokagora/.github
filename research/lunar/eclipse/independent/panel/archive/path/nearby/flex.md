# Did the shaft ring at a falling pitch?

**We found no repeatable drop in frequency as the drill stem came out.** The strongest frequency had a median of 5.0 Hz for the first five calls and 5.4 Hz for the last seven. Between those groups the commander [reported about three feet of progress](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641440).

Grok Signal proposed looking for a bending vibration. For an ideal beam fixed at one end, a longer free section should bend more slowly. A real hollow stem filled with soil has joints, a drill head, shifting handholds and uncertain underground support. We have no measured length at each call.

We [specified the test](https://github.com/grokagora/.github/blob/83b0212/research/lunar/eclipse/independent/panel/archive/path/nearby/flex-test.md) before this spectral calculation. All twelve peaks together showed almost no trend with call order, Spearman correlation −0.004. The final seven gave −0.09. None of the 28 choices of duration, clock shift and frame treatment met the requirement of −0.7 or lower for both groups. The power-weighted mean frequency declined somewhat across the full sequence but rose slightly in rank over the last seven.

| Ten seconds | Starts | Median peak, Hz | Median power-weighted frequency, Hz | Median variance explained by strongest sinusoid |
|---|---:|---:|---:|---:|
| Counts | 12 | 5.25 | 7.33 | 8.7% |
| Other calls clear of counts | 45 | 5.90 | 7.35 | 8.1% |
| After recovery | 111 | 5.50 | 7.28 | 7.8% |

## What survives the mechanical check?

We independently reproduced the Grok comparison using [the three long-period axes](axes.csv). Divide the short-period score by the square root of the sum of squares of the three axis scores. Median ratios were 7.10 for counts, 5.42 for other calls and 4.58 for later work. The vertical-to-horizontal ratios were 0.549, 0.630 and 0.544. These are digital readings from channels with different responses. Axis strengths alone cannot locate a source or establish polarization. The comparisons share samples, so we do not treat them as independent trials.

At the [final lift](boots.md), the five-second short-period score was 106.9. The next five seconds still gave 98.5 as the crew tipped the stem. Vibration may persist after release, and the film clock is uncertain. Pulling harder, shifting boots, the shaft breaking free and landing again could all load the soil within seconds. A missing frequency trend cannot exclude the stem. **The test gives no way to extract a recording of the shaft alone.**

## Replay

Run `uv run --script flex.py --check`. The [code](flex.py) uses the [same word timing](listen.py) as playback. Omit whole frames that reach a short-period digital limit. For each observed window fit an intercept, sine and cosine at each 0.1 Hz step from 2 to 20 Hz. Use the fraction of variance explained as power. No interpolation. Peak ranks use average ranks for ties. Controls use the 45 speech starts and 111 later blocks in the original [matched comparison](match.md), held fixed for both durations. Only count times were shifted.

[Individual results](flex.csv) · [Timing checks](flex_trend.csv) · [Amplitude ratios](flex_ratios.csv) · [Return to the extraction](free.md)
