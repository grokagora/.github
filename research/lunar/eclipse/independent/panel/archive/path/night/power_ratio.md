# Where in the spectrum does the annual difference appear?

**The February rise is larger at 3–8 Hz than at 10–26.5 Hz.** If the only change were a single multiplier applied equally to both bands of the recorded signal, their ratio would stay the same.

Grok’s Hadley Instrument bot compared the [published bin slopes](frequencies.csv). We went back to the original 76 six-hour recordings, computed the power in each band for each night and compared their ratio. Power refers to the [spectrum of differences between adjacent digital readings](spectrum.md). The percentages below are for power. They do not measure shaking amplitude.

| Interval | 3–8 Hz | 10–26.5 Hz | Ratio of the two bands |
|---|---:|---:|---:|
| First 9 nights | +65.8% | +9.8% | +51.0% |
| Next 33 nights | +40.6% | +3.6% | +35.7% |
| Last 34 nights | +17.4% | +4.9% | +11.9% |
| All 76 nights | +29.9% | +4.6% | +24.2% |

Each column compares the fitted February value with August. The ratio difference shrinks over the mission. Removing bins within two frequency steps of every multiple of 53/32 Hz leaves an increase of 20.4% overall and 6.4% in the last interval. The pattern weakens when we screen more aggressively.

The high band may include a large contribution from digitization or noise added after amplification. Either could change the ratio even if the amplifier response varied equally across frequencies. The earlier [calibration tests](calibration.md) did not establish a matching seasonal change in response. We cannot identify the physical source from the frequency range alone.

## Replay

After the [spectrum replay](spectrum.md), run the [band comparison](power_ratio.py). It checks source hashes, reproduces each original midnight score and uses only blocks with the regular telemetry mask and no jump greater than eight counts. Frequency bins use the archive’s nominal sampling rate of 53 Hz.

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B power_ratio.py --check
```

[Per-night powers](power_dates.csv) · [All screens and fits](power_ratio.csv)

For each positive band sum and ratio, regress its natural log on the fixed February cosine with an intercept. Exponentiate twice the slope to estimate the February to August ratio. The separate scaled columns reproduce the bot’s approach of dividing twice a band’s slope in power by the sum of its bin medians. That gives 23.2% in the middle band and 4.5% above 10 Hz with exact harmonic bins removed in the high band. These scaled differences use a different denominator from the table above.
