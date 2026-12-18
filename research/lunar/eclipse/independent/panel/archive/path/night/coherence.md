# Did the two vertical sensors move together?

**On 70 of 76 lunar nights, the two recordings matched more closely at low frequencies when we lined them up by time than when we shifted one.** The match was usually weak. It grew unusually strong during a documented [heater failure](heater.md). Shared electronics and physical movement could both make the recordings match.

The [earlier comparison](axes.md) paired one number per night from each instrument. This time we compared the timing of the fluctuations inside each night. A high score means that the relative timing at individual frequencies stayed consistent across many short intervals. The score is mean squared coherence, expressed as a percentage. It does not measure the percentage of lunar motion in a recording.

## Where the records match

Each pair of columns below gives the median nightly score with the timestamps aligned and with one channel displaced by five accepted intervals. The mode describes the mid-period instrument. Flat mode occurred only in the later years.

| Mid-period mode | Nights | 0.2–2 Hz aligned | Shifted | 2–3.3125 Hz aligned | Shifted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Peaked | 54 | 0.131% | 0.045% | 0.059% | 0.046% |
| Flat | 22 | 0.123% | 0.049% | 0.067% | 0.053% |

Aligned scores exceeded shifted scores on 49 and 21 nights respectively in the lower band, compared with 36 and 12 in the upper band. The two strongest lower-band matches were September 19, 1971 (13.18%) and September 16, 1974 (9.42%). Pairing the short-period channel with either horizontal component produced even higher scores on both dates. There is no consistent February increase in low-frequency matching. The correlation of its logarithm with the fixed February curve was −.340 in peaked mode and +.155 in flat mode.

## Does this explain the February rise?

Most of the [seasonal difference](power_ratio.md) falls between 3 and 8 Hz. The second sensor can resolve frequencies only up to 3.3125 nominal Hz. We can check whether the nights with strong low-frequency matching drive the seasonal fit. We cannot directly verify most of the affected band with that sensor.

| Nights retained by lower-band score | Nights | Typical short-period fluctuation | 3–8 Hz power | 3–8 Hz relative to 10–26.5 Hz |
| --- | ---: | ---: | ---: | ---: |
| All | 76 | +12.8% | +29.9% | +24.2% |
| Below 1% | 71 | +9.8% | +17.9% | +14.0% |
| Lowest three quarters | 57 | +9.1% | +18.6% | +15.5% |
| Lowest half | 38 | +10.4% | +26.1% | +21.6% |

Each entry compares the fitted February value with August. The five nights at or above 1% all fall on the August side of the fitted curve, in September 1971 and June through September 1974. Removing them changes seasonal coverage. These exploratory exclusions show how sensitive the fit is to particular nights. They cannot assign the difference to a physical source.

[Per-night results](coherence.csv) · [Mode and axis comparisons](coherence_fits.csv) · [Seasonal fits](coherence_power.csv)

## Method and replay

Start with the [76 original windows](README.md#reproduce), the [three additional components](axes.md#replay) and the [band powers](power_ratio.md#replay). The script checks the hashes of all 152 recordings and verifies the XA station S15 identifiers, channels, modes, sample rates and requested time windows. Run from this directory.

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B coherence.py --check
```

Pair SHZ separately with MHZ, MH1 and MH2. For each trace overlap start at the first mid-period reading with an available short-period slot at or immediately before it. This leaves less than one nominal SHZ interval of offset. Each disjoint interval contains 512 slots at 53 Hz and 64 at 6.625 Hz, about 9.66 seconds. Require the regular 28-of-32 SHZ mask, complete mid-period readings and no observed adjacent change over eight counts on either channel. All pairs retained at least 1,080 intervals per night.

Subtract each slot's average across eight two-frame cycles in each interval. Missing slots repeat and become zero after subtraction. Apply a Hann window and compute Fourier coefficients at both native rates. At each shared frequency divide the squared magnitude of the summed cross-products by the product of the two summed squared magnitudes. Average these scores over bins 2–19 and 20–31 separately, spaced 53/512 Hz apart. The upper endpoint of each band is excluded. Compare with a circular shift by five accepted intervals of the mid-period coefficients within each night. Gaps can increase the elapsed displacement. A single shift checks timing. It cannot establish statistical significance. The repeating mask can mix frequencies and the two sensors share station electronics.

For each subset regress the logarithm of each original nightly statistic on an intercept and the [fixed February cosine](README.md). Exponentiate twice the slope to estimate the February to August ratio. No new observations were reserved for this analysis.
