# Does the thermometer leak into the seismic record?

**There is a detectable difference between odd and even telemetry frames during the September 1974 heater failure. Removing the pattern leaves the annual association.** The short-period fluctuation remains about 10% higher on the fitted February curve than in August.

[The instrument manual](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=120) describes eight science signals sharing one analog-to-digital converter. [Word 37](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=378) alternates between the seismometer thermometer on odd frames and a slow horizontal tidal measurement on even frames. An electrical disturbance from switching inputs might cause a detectable difference between odd and even short-period samples, especially near word 38.

## A stress test

During the [thermal shutdown](heater.md) the two inputs reached opposite limits. The table shows daily median input codes and mean odd minus even short-period readings in raw counts. The [full table](mux_days.csv) includes every recorded short-period position on all eleven days.

| September 1974 UTC | Thermometer | Tidal Y | Word 36 | Word 38 | Word 40 | Word 50 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 530 | 303 | −.001 | −.024 | +.015 | +.022 |
| 15 | 0 | 1023 | +.035 | −.055 | −.098 | +.427 |
| 16 | 0 | 1023 | +.042 | −.049 | −.092 | +.383 |
| 17 | 0 | 1023 | +.049 | −.042 | −.106 | +.399 |
| 19 | 335 | 489 | +.010 | +.011 | −.008 | +.045 |

The largest difference on September 15–17 appears well after word 38. We picked word 50 after examining the data. Several channels hit their limits and word 35 also alternates inputs. These observations cannot isolate a single source of interference.

## All 76 lunar midnights

For each of 24 adjacent pairs, subtract the mean difference separately for the 45 odd and 45 even frames in each 54-second scan. That removes patterns that repeat every two frames, even if they change between scans. The [earlier spectral check](spectrum.md) removed a repeating waveform one frame long.

| Selection | Correlation with February | Fitted February vs August |
| --- | ---: | ---: |
| All pairs | +.517 | +10.3% |
| Subtract odd and even means separately | +.529 | +10.5% |
| Only 18–20 and 20–22, inside a run of short-period words | +.479 | +11.0% |
| Only 36–38 and 38–40, next to the alternating input | +.536 | +11.4% |
| Odd frames alone | +.519 | +10.4% |
| Even frames alone | +.508 | +10.1% |

Each pair separately gives a [positive fitted contrast](mux_scores.csv), ranging from 8.6% to 11.5%. The pairs share waveforms and observation dates. This tests where the pattern occurs in the data stream. It provides no independent replication.

The thermometer’s own rapid changes had little correlation with February (−.048) or log short-period fluctuation (−.138). Compute the pooled RMS of 44 successive differences between odd frames per scan. Use it without a logarithm because 20 nights have zero observed variation. The coarse readout and slower sampling limit this control. A seasonally varying amplifier or another effect across all positions remains possible.

## Replay

Run after the [heater check](heater.md#replay) using the same tape directories. The [script](mux.py) retains 24,845 scans from [the receiver check](receivers.md#methods-and-replay) with jumps no larger than eight counts. Apply the same eight-count screen to the thermometer differences for that control alone. No additional scans fail. For each short-period comparison use the log of the median scan RMS. The [nightly values](mux.csv) label pairs by the first word. The daily stress test uses the same scan criteria applied separately to each full UTC tape.

```sh
uv run --python 3.12 --with numpy==2.5.5 python -B mux.py --check
```
