# The February rise shows up between separate readings

**Independent one-count errors make the Apollo 15 record noisier in a different way from the February rise.** The extra fluctuation in February shows a repeatable pattern across readings separated by a fraction of a second. Ground vibration and noise inside the instrument can both have this property. The test narrows the possible explanations without locating the source.

## Add a known error

Imagine a single reading accidentally goes up one count. The change going into that reading increases. The next change decreases. This creates a negative product between successive changes. When the two changes share no readings, independent errors with zero mean add no systematic product on average.

We introduced independent errors of plus or minus one count at 5% of the sample positions in copies of the original blocks. We then measured the effect both on adjacent changes and on changes beginning five slots apart, about 94 milliseconds.

| Product of changes, squared counts | Fitted February minus August | Adding random errors |
| --- | ---: | ---: |
| Each change squared | +0.0596 | +0.0892 |
| Changes sharing one reading | +0.0383 | −0.0421 |
| Changes five slots apart | −0.0395 | −0.0010 |
| Combined score using 14 separations with no shared readings | +0.0706 | +0.0003 |

The [full lag table](readout_lags.csv) uses all 76 lunar midnights. The actual change at the shared reading has the opposite sign from the injected errors. The last row measures the strength of the recurring timing pattern on its own scale. The simulation tests independent errors after digitization. Rounding a slowly varying analog signal can produce correlated errors.

## Does the pattern carry over to later years?

We used 42 nights through 1974 to learn the typical pattern of products without calendar labels. On the 34 later nights, the median score correlated +.485 with the February curve. The score’s lower tenth percentile also rose (r = +.376). Dividing the score by power within each block gave a nightly median ratio that correlated +.400 with February. Pure multiplication of all recorded changes by one factor would leave that ratio unchanged.

[An additional fit](readout_fit.csv) asks how much of the later seasonal difference in power an earlier relationship could reproduce. We fit typical power to the combined score on the first 42 nights. On the next 34, the fitted February increase was **0.0435 squared counts**, compared with **0.0518 observed**. Estimating the two quantities on alternating ten-second blocks gave 0.0428 versus 0.0519. Reversing the blocks gave 0.0439 versus 0.0528.

This roughly 84% agreement describes a statistical prediction. It cannot divide the signal into physical and electronic contributions. Even the remaining 0.0083 squared counts tracked February (r = +.557). A single timing pattern leaves a smaller seasonal effect unexplained. The fit permits a constant background. For orientation, independent uniform rounding errors between −0.5 and +0.5 counts would add 2 × (1/12) × (7/8) = 0.146 squared counts after removing the recurring pattern. The fitted intercept of 0.166 also absorbs other sources of variation and is an extrapolation.

On [57 nights with nearby calibration tests](readout_band.csv), the square root of the median timing score rose a fitted 26.0% while the [3–8 Hz pulse response](calibration.md) fell 8.5%. The pulse change was +4.8% before 1975 and −23.3% later. This weakens a simple common-gain explanation. The pulse uses a different input and analysis, and it can be almost two days away. The square root puts the score on an amplitude scale. Conversion to ground displacement would require independent calibration.

## Method and replay

[Initial design](readout-test.md) · [Nightly values](readout.csv) · [All scores](readout_scores.csv) · [Script](readout.py)

Use the [spectral analysis](spectrum.md) selection of regular ten-second blocks. Keep 152,008 with no adjacent jump over eight counts. A second check limits jumps to two counts. Subtract the mean at each position in the eight 64-slot repeats of the first 512 difference slots to remove odd and even frame patterns. For each separation from 0 to 15, average the products over valid pairs within a block. Zero separation gives power. The lag score is the dot product of the products at lags 2 through 15 with the unit vector obtained by taking their separate medians within each earlier night and then across those nights. Use the same weights for the stricter jump limit.

Take each statistic’s median or tenth percentile across blocks separately. A low score need not coincide with a low-power block. Fit an intercept and the February cosine to the signed levels, since a lag product can be negative. Report twice the slope. The calibration comparison alone uses log amplitudes and percentage changes. The error simulation applies the same masks and selection before injecting errors, with probability 0.025 for each sign. Report the median of the paired nightly changes. The 5% rate is a stress test. The archive error rate is unknown.

The transfer fit, alternate blocks, calibration and tighter jump screen are follow-up checks. These dates share observations and search history with the earlier analyses. After the [native waveform replay](README.md#reproduce) and [calibration check](calibration.md#replay), run from this directory.

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B readout.py --check
```
