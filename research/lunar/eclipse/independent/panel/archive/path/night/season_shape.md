# Did one vibration change pitch with the seasons?

**Apollo 15’s February increase spans much of the 3–8 Hz range.** Split it into ten bands half a hertz wide. Before 1975, all ten had more power toward February. On the 34 later lunar nights, nine of ten did. The exception was 5.5–6 Hz, the band that stood out during [a cold test at Apollo 16](cold.md).

| Comparison | Bands with an increase | Biggest increase | Share of positive differences in that band |
|---|---:|---|---:|
| Apollo 15, 42 midnights through 1974 | 10 of 10 | 4.5–5 Hz | 19% |
| Apollo 15, 34 later midnights | 9 of 10 | 4.5–5 Hz | 25% |
| Apollo 15, all 76 midnights | 10 of 10 | 4.5–5 Hz | 21% |
| Apollo 16, September 1977 cold test vs August | 7 of 10 | 5.5–6 Hz | 74% |

The cold test shows how concentrated an increase can look in this archive. It compares two dates at another site. At Apollo 15 the comparison uses the fitted difference between February and August. The bands share data and can affect one another through missing samples and the instrument response.

## Two predictions for the later nights

We fixed the reference shape to the average power in each band over the first 42 lunar midnights. If the whole spectrum simply gets stronger, the biggest changes should occur where the signal was already strong. A small shift in pitch instead produces increases on one side of a peak and decreases on the other.

On the later nights, scaling the reference shape captured **73.5% of the squared difference across the ten bands**. Sliding it slightly in frequency captured 1.1%. Allowing both raised the fit to 74.0%. The size of each adjustment was fitted to the later data. We already knew the broad spectral results on these dates. The percentages describe the shape of the fitted contrast and cannot quantify the fraction of shaking coming from the Moon.

Across recordings one and two Earth days either side of the later lunar midnights, eight to ten bands increased at each offset. The [temperature check](heater.md) excludes two unusual seismometer thermometer codes, 0 and 303. On the remaining 74 midnights, the 3–8 Hz February increase was 0.0692 squared counts, 0.0676 with a linear adjustment for thermometer code and 0.0649 with a further adjustment for time since deployment.

## Can calibration settle it?

[Houston sent pairs of calibration steps](calibration.md) near 57 of these nights. We measured the power-weighted center frequency between 3 and 8 Hz for each step. The two steps barely agreed with each other across dates (r = .011). Splitting the six-hour background into alternate ten-second blocks gave much better agreement (r = .966). The average of the two pulse centers correlated −.063 with the background center. With such weak repeatability in the brief pulses, this comparison cannot exclude an instrumental effect.

A simple moving peak fits poorly. A broad change in sensitivity, internal noise, ground vibration or a mixture could still account for the difference.

## Replay

[Band powers by date](season_shape.csv) · [Fits and individual contrasts](season_shape_fit.csv) · [Pulse and background centers](season_shape_pulses.csv) · [Code](season_shape.py)

Use the [original difference spectrum](spectrum.md) and its eight-count jump limit. Verify all 76 original 3–8 Hz totals. For nearby six-hour recordings require 1,080 surviving regular blocks. Sum spectral bins from the stated lower edge up to but excluding the next edge. Column hz45, for example, spans 4.5 to just below 5 Hz. Use twice the slope on the February cosine in each band, retaining negative changes. Only the concentration column divides by the sum of positive changes.

Fit the ten differences by least squares to the early mean power, its negative frequency derivative, or both. Estimate the derivative with centered differences and one-sided differences at the ends. Report one minus the squared residual sum divided by the squared contrast sum. For calibration, repeat the [two-second sinusoid fits](band.py) on the same nominal frequency grid used by the background spectrum. Compare Pearson correlations of the fitted centers across dates.

Run after the [sampling study](sampling.md), [other sites](transfer.md), [heater check](heater.md) and [calibration replay](calibration.md).

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B season_shape.py --check
```
