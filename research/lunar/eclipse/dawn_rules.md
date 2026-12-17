# Encoding a morning

The [earlier plan](dawn.md) sets the dates, alarm budget, success criteria and terrain test. The actual source for this reader is [dawn.py](dawn.py). We tested versions on the early months while the rest of the archive was being collected. No seismic timings after June 1975 were used to select the sunrise readers. The predictions of terrain delays and the early Apollo 15 temperature check were available before completion of training. We keep those separate from the smooth-horizon sunrise target.

**Signal processing.** At each station, consider four half-hour measurements from the eclipse study. Two measure the 80th percentile of differences from a pair of amplitudes each minute. These pairs are either adjacent samples or 51 samples apart on the 53 Hz grid. The other two use every amplitude for first-difference energy or 4 and 8 Hz bands and keep the median across ten-second blocks. Mark bins with fewer than 90 valid blocks missing. Each reader gets one station at a time.

**Search.** Find one threshold to turn a measurement into a bit. Search the ten training quantiles in the code and collapse ties. Separately test keeping the log measurement as a real value, scaled and clipped at each of four pairs of training quantiles. The real-valued method uses all the same candidate measurements and window widths. Each model sees the same labeled early mornings. It learns the average sequence for 12, 24 or 48 hours either side of the nearest half-hour boundary, ignoring missing bins. Compare sequences by mean squared difference from that pattern. Try uniform weights and weights proportional to the absolute difference between the average morning at that offset and the average on all early dates. The search prioritizes early hits within one hour, then three hours, then smaller total errors capped at six hours, then shorter windows. The code order breaks remaining ties. This is a supervised fit. The selected early scores are in-sample.

**Scan.** Evaluate every half-hour boundary, requiring 80% of slots and 75% of weight available. Take the smallest loss first, rounded to ten decimals, breaking ties in favor of earlier slots. Suppress only candidates strictly closer than 72 hours. Take 28 choices per site in the 823-day later interval. Report the nearest geometric morning for every alarm, even when it misses. Also run a control using only the gap pattern with 24 hours on each side and deviation weights. Give the calendar the last known true morning at that site before the test period, then add a fixed 29.53059 days each time. It does not get to reset on later dates.

**Storage.** Pack each station in order 14, 15, 16. Its 39,504 bits are followed by 39,504 validity bits. Most significant bit comes first. Missing values store a zero with validity zero. The data are 29,628 bytes including masks. A decoder also needs the trained templates, weights and decoding code. Acquiring, aligning and summarizing the original signals, model selection and any earlier investigative work are separate costs.

## Selected on the first 18 months

| Station | Bit feature | Threshold | Template width | Training hits within an hour | Real-valued training hits |
| --- | --- | ---: | --- | ---: | ---: |
| 14 | 4 and 8 Hz bands | 40.8552 | 96 h | 15/19 | 12/19 |
| 15 | Adjacent pair | 0.5652 | 96 h | 18/18 | 18/18 |
| 16 | Pair 51 samples apart | 1.8482 | 96 h | 17/18 | 18/18 |

The [full precision rules](dawn_rules.json) specify all thresholds, reference sequences and weights. The first fitting run took about 3.3 seconds including import and loading on this machine. A second fit reproduced the file. The code only opens bins through June 1975 during development. We have no test scores at this point.
