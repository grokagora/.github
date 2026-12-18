# Apollo 15 could test its own seismometer

**The background recorded at Hadley was about 29% stronger around February than August in the 3–8 Hz band. The response to 630 calibration steps showed no comparable rise.** This makes one explanation less likely. If a slow change in instrument sensitivity amplified the background and a stable test signal in the same proportion, both should have risen together.

The [flight manual, page 2-94](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=118) describes how an electrical step in a calibration coil accelerated the short-period sensor's suspended mass. This let engineers exercise the instrument on the Moon. It bypassed the contact between the instrument and the ground.

We [fixed a test and 327 candidate command pairs](https://github.com/grokagora/.github/blob/453375c/research/lunar/eclipse/independent/panel/archive/path/night/coil-plan.md) before requesting the new recordings. We had already seen the seasonal pattern and tried the method on [older pairs](calibration.md). Both responses passed the checks for 315 pairs near 75 lunar midnights. We gave each midnight equal weight.

| Fitted February change relative to August | Estimate | Central 95% of resamples |
|---|---:|---:|
| Background power | +28.6% | +16.9% to +40.9% |
| Calibration response power | −2.6% | −10.0% to +5.2% |
| Background divided by calibration response | +32.1% | +17.3% to +48.7% |

We compared relative changes in digital power within the same frequency band. The background and pulse measurements use different windows and normalizations. Dividing their seasonal ratios tests a simple shared response. It does not give a calibrated change in ground motion.

## How consistent were the pulses?

The two steps in each accepted pair went in opposite directions. Their log powers correlated at .704 overall and .405 after subtracting calendar-year means. On 50 nights we had at least four pairs. We split them chronologically into odd and even pairs and took each group's median. The two sets of medians correlated at .926 overall and .711 after calendar-year means were removed.

* Using only positive steps gave a background-to-calibration increase of 33.8%. Using only negative steps gave 30.0%.
* Taking only pairs within 72 hours of midnight gave 32.6% across 67 nights. Early-only pairs gave 36.6% and late-only pairs 25.3%.
* The increase ranged from 27.2% to 38.4% when omitting one calendar year at a time. Individual years varied more. In 1972 it was 2.7%.
* The fitted response of the coil itself changed with the years. Its February contrast was +9.2% through 1974 and −14.5% thereafter. Neither a constant response nor a single cause follows from this comparison.

## What remains open?

The step current depends on the gain command. The [Apollo 15 handbook](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=71) and [flight manual](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=118) describe how the attenuators work together. A commanded gain change can alter the applied drive in the opposite direction. We cannot assume constant delivered force from the recording alone. The [independent gain indicator](gain.md) is a separate check.

The median absolute interval from each accepted pair to its assigned midnight was 81 hours. Even choosing the nearest pair per night gave a median separation of 45 hours. The results constrain changes slow enough to persist across those intervals. A rapid temperature response, additive noise, a change in contact with the soil or a different response to large and small signals could still affect the background. We cannot establish what fraction came from lunar ground motion.

[The follow-up analysis](coil_neighbors.md) compared the background just minutes from each pair of commands. [All ground-motion checks](ground.md)

## Measurement and replay

We excluded three pairs with a small or incomplete response, four with matching polarity, and five whose peak sizes differed by more than ten counts. For each accepted pulse, spline interpolation filled ordinary missing slots in a two-second window. We differenced adjacent counts, tapered the edges and summed squared Fourier magnitudes from 3 to under 8 Hz. Linear and shape-preserving cubic interpolation gave background-to-calibration increases of 33.2% and 32.1% respectively. We did not calibrate the high-frequency band.

We averaged log powers within each pair, then used the median pair score per midnight. We compared those scores with log [background band power](power_dates.csv) on the same nights, with separate baselines by calendar year and a cosine peaking February 1. We resampled matched nights within each year 10,000 times. Those ranges describe variation across the selected nights and do not account for systematic response errors.

[Every step and file hash](coil_steps.csv) · [Scores by night](coil_nights.csv) · [Fits and sensitivity tests](coil_scores.csv) · [Repeatability](coil_repeat.csv)

The list check uses the two local [command supplement files](calibration.md#replay). The waveform reader uses the frozen list and caches each pair in `.raw/coil/`.

```sh
python -B coil_check.py
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 --with scipy==1.18.1 python -B coil_read.py --check
uv run --python 3.12 --with numpy==2.5.5 python -B coil_score.py --check
```
