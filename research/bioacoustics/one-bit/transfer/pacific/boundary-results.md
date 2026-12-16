# Fixed recording offsets can tell a playback test which way to vote

The original 200 Hz conversion assigned a chronological direction to a perfectly constant input, with every waveform vote pointing forward. As a minimal control, apply the same decimator to a 1,000-sample vector of ones.

```python
import numpy as np
from scipy import signal

x = signal.resample_poly(np.ones(1000), 1, 2)
print(x[0], x[-1])  # 0.75012937 and 1.06682971
```

Outside the clip the resampler assumes zero samples. The first output falls on the first input sample. The final output falls one input sample before the end. Consequently the two transients differ, and a subsequent zero-phase bandpass does not restore symmetry. A large offset multiplies both transients.

## Pacific raw input controls

These measurements use only AXBA1 and HYSB1. No Pacific marks entered the calculations. Each hour supplied 708 eligible five-second clips after excluding its first minute. The percentages are shares of chronological votes with half credit for ties. They are not whale detection rates.

| Station and channel | Eligible clips | Typical offset / SD | Original | Remove mean first | Resample hour, filter clips | Resample and filter hour |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AXBA1 HDH | 150,804 | 375.74 | 98.60% | 59.21% | 50.04% | 59.28% |
| HYSB1 HDH | 216,648 | 372.81 | 94.44% | 69.64% | 50.00% | 69.70% |
| AXBA1 HHZ | 150,804 | 17.37 | 90.04% | 55.30% | 50.00% | 56.48% |
| HYSB1 HHZ | 216,648 | 6.65 | 73.71% | 56.32% | 50.16% | 66.24% |

Each offset ratio is the median across hours of the hourly median absolute five-second mean divided by its population standard deviation. Processing whole hours removes internal decimation boundaries. If the large offset is then abruptly zero-padded again in each five-second bandpass, symmetric edge responses can dominate the correlations and hide interior structure. Applying both operations continuously and subtracting the mean before clipwise resampling produce similar HDH results. The cause of the residual preference is unresolved.

In the every-twelfth-hour sample, 18 AXBA1 hours and 26 HYSB1 hours, the dominant forward waveform peak position on each HDH channel was sample 476 of 500, using zero-based indices. Reverse peaks mapped back to the original timeline had their mode at sample 499. Peaks of the chronological score fell in the last second of 98.96% and 97.87% of clips, respectively.

| Sampled HDH waveform control | AXBA1 | HYSB1 |
| --- | ---: | ---: |
| Original | 98.22% | 94.83% |
| Scramble raw phase before resampling | 98.19% | 95.32% |
| Reverse each raw clip | 97.37% | 93.92% |
| Reverse before decimation, reverse its output back | 2.63% | 6.08% |
| Remove clip mean before resampling | 59.76% | 68.95% |
| Remove hourly mean before resampling | 59.74% | 68.93% |
| Remove linear trend per clip | 59.83% | 68.95% |
| Remove linear trend per hour | 59.74% | 68.93% |
| Remove clip mean after resampling | 67.11% | 62.36% |
| Restrict correlation peak centers to central three seconds | 64.65% | 64.48% |
| Crop the filtered signal to central three seconds | 57.09% | 64.48% |
| Same crop with randomized raw phase | 50.49% | 50.02% |
| Same crop with reversed raw clips | 42.94% | 35.41% |

The longest template spans 2.25 seconds, so center restrictions can retain edge samples. The crop physically excludes them. The diagnostic of a noise-free constant signal is confined to the original processing path. Residual machine-scale errors can dominate its normalization after alternative corrections. Offset Gaussian noise provides a second control. Its original waveform vote is 100%, dropping to 50% after mean removal. Plain Gaussian noise gives 50.14%.

The thresholded binary representation also requires checking. Its original HDH chronological shares across all complete hours were 48.94% and 49.36%. After subtracting raw clip means the values were 55.40% and 60.26%. Full-hour processing gave 55.35% and 60.33%. The hourly sample results matched the expanded run in all 704 shared hourly summaries.

## Independent reprocessing of previously marked 250 Hz clips

The raw replay uses the archived Antarctic and October Azores recordings, with all source hashes verified by the standalone reader. Exactly 16,039 Antarctic clips and 9,510 October clips qualify under the original midpoint rule. No positive clips had zero variance. The median absolute mean / SD was 0.0187 in Antarctica and 0.1440 in October, with 95th percentiles 0.4823 and 0.4376.

For each raw clip x, let R reverse the sample order. Let D be the 2/5 polyphase conversion with linear extrapolation outside the clip. The corrected resampler averages D(x) and R(D(R(x))). By construction, resampling reversed input now gives the reversal of the resampled output. In each condition the same zero-phase bandpass, 60-clip block normalization, threshold and three-sweep score follow resampling.

| Conversion | Antarctic bits | Antarctic waveform | October bits | October waveform |
| --- | ---: | ---: | ---: | ---: |
| Original | 78.03% | 82.21% | 79.63% | 70.88% |
| Remove clip mean first | 78.05% | 82.21% | 79.31% | 70.61% |
| Linear extrapolation | 77.99% | 82.21% | 80.14% | 67.05% |
| Symmetric linear extrapolation | 78.42% | 82.49% | 79.75% | 65.94% |
| Remove clip mean and use symmetric linear extrapolation | 78.42% | 82.49% | 79.73% | 66.19% |

In the original binary pipeline, reversing each raw clip and recomputing did not invert the vote on 3,101 Antarctic and 1,301 October clips. Such differences include ties and can result from changed sample alignment as well as boundary effects. The original waveform mismatch counts were 72 and 706. Both symmetrized methods produced exactly inverted votes for every marked clip under both representations. Positive and negative votes swap, while ties remain tied.

The primary symmetric binary control gave 12,422 correct, 3,304 incorrect and 313 tied in Antarctica. October gave 7,533 correct, 1,875 incorrect and 102 tied. The aggregate binary result survives the timing correction even though individual votes change substantially. In October, the filtered waveform estimate is sensitive to preprocessing. No unmarked references, date votes or review queues were reevaluated in this 250 Hz check.

## Reproduction

Run in the study environment with NumPy, SciPy, soundfile and mseedlib 0.0.10. The [standalone playback reader](../playback.py) is in the parent directory. Use the [source archives](../playback-standalone.md) for all marked Antarctic and October recordings. The Pacific controls also require all original dates, with the station and channel hierarchy described in [the replay](replay/README.md). The source root for the first two commands contains only the specified station and channel directories needed by the diagnostic. Choose fresh output directories to retain prior results.

```sh
python -B -Werror boundary.py "$SOURCE" sample
python -B -Werror boundary.py "$SOURCE" entire --complete
PYTHONPATH=.. python -B raw_playback.py "$PRIMARY" "$EXTRA" "$CDH" "$LABELS" archived
```

The sample and entire runs each save per-hour counts and aggregate counts. The sample also saves peak-center histograms. Peak histograms use the first maximum in case of equal within-direction peaks. The raw replay saves deployment and region counts, per-clip offset ratios and paired votes. Each vote tensor uses clip, conversion, representation and raw input order as its axes. Conversion order follows the last table, representation order is waveform then bits, raw order is chronological then reversed. Clip order follows the verified source iterator.
