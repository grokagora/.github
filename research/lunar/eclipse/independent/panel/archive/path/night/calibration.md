# What happened when Houston sent a test signal?

**The seismometer's response to a calibration step changed appreciably over the mission. Its changes did not consistently follow the February pattern.** We compared test pulses with the short-period fluctuations near the same lunar midnights. This checks an instrumental explanation. It cannot turn the fluctuations into a measure of ground motion.

## Command records and measured responses

The [Apollo 15 handbook, page 5-20](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=71) explains that command 065 toggles the short-period calibrator. Command 067 changes signal gain and the current used for calibration. The [gain table](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=113) gives complementary attenuation settings. Our [direct gain check](gain.md) uses the reported switch position independently of pulse size.

In the [command supplement](https://iopscience.iop.org/article/10.3847/PSJ/ac87af), commands 3, 5 and 12 refer to short-period calibration, short-period gain and thermal control. Nine midnight windows contained at least one of these with confirmed acceptance and clear quality flags. Removing all nine changes the February correlation from .615 to .612. Removing even the flagged entries gives .591 on 65 nights. See [receipts](receipts.csv) and [nightly counts](commands.csv). Automatic switching can occur without a command record.

We [fixed the first rule](https://github.com/grokagora/.github/blob/42812da/research/lunar/eclipse/independent/panel/archive/path/night/pulse.md) after seeing pulses in the original records. For each midnight choose the nearest pair of accepted calibration commands 20–120 seconds apart, within 48 hours. There were 58 pairs. The April 1973 request returned no waveform. The other 57 had opposite steps. Measure the absolute peak and the square root of the sum of squared deviations from the local median within one second of that peak. Average the two responses. Each correlation below uses the same nights as its row and the log of each positive measure.

| Comparison | Nights | Fluctuation vs February | Peak vs February | Pulse norm vs February | Fluctuation divided by norm vs February |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Original pairs](injections.csv) | 57 | +.636 | −.098 | −.090 | +.332 |
| [Extended pairs](extended.csv) | 75 | +.618 | +.068 | +.010 | +.280 |

Many commands in 1976–77 were about five minutes apart. The extension allowed 20–600 seconds within seven days. It includes a suspect 504-count peak opposite a 201-count step in December 1976. Both remain in the table. The ratio has a lower correlation in both comparisons. Its fitted log slope on the February cosine is +.069 versus +.053 before division on the 57 nights, and +.059 versus +.061 on the 75 nights. The extra spread from dividing by a drifting response weakens the correlation even when the fitted amplitude changes little. A calibration step and background fluctuations can excite different frequencies. A direct correction based on pulse height would be unjustified.

## Could a narrower change be hiding in the pulse?

The [frequency analysis](spectrum.md) puts most of the annual change in the 3–8 Hz band. We [specified a second measure](https://github.com/grokagora/.github/blob/39c1134/research/lunar/eclipse/independent/panel/archive/path/night/pulse.md) in that band for the original pairs. At each half-hertz from 3 to 8, fit a constant, sine and cosine to the valid adjacent differences within one second of each peak. Take the square root of the sum of the squared sine and cosine coefficients across the band, then average the two steps.

All 57 [pairs](band.csv) qualified. The log response correlated −.145 with the February curve. The mean share of squared amplitude above 5.5 Hz correlated +.016. Dividing the nighttime fluctuation by the band response left a correlation of +.294. The response itself gave +.089 before 1975 and −.386 from 1975 onward. The brief records, repeating holes in the samples, uneven seasonal coverage and changes over time limit this check. We found no consistent February increase in this pulse measure. A complete frequency response would require the calibration current and a physical model of the instrument.

## Does the background change while calibration is on?

The [23 sustained changes](gain.md) suggested it might. A stronger control looks for a change that reverses when the state switches back. We [fixed that test](pulse.md) and compared the inside of each command pair with four minutes on each side. We excluded ten seconds around each pulse, required three usable ten-second blocks inside and twelve on each flank and rejected the pair with mismatched peaks. A positive first step means the calibrator is on between pulses. The polarity agrees with the direct status changes.

| [On/off comparisons](switches.csv) | Pairs | Higher while on | Median ratio |
| --- | ---: | ---: | ---: |
| All eligible pairs | 63 | 34 | 1.013 |
| On between the steps | 40 | 24 | 1.017 |
| Off between the steps | 23 | 10 | 0.990 |
| Exclude every date represented in the first switch study | 43 | 23 | 1.013 |
| Exclude blocks with jumps above eight counts | 62 | 33 | 1.011 |

The original 1.140 median ratio around single changes did not repeat at that size. The paired test uses shorter calibration intervals and different times. It cannot exclude a gradual effect from leaving the circuit on for many hours.

## Replay

After [retrieving the native waveforms](README.md#reproduce), place cvtfp_15.csv and cvtfw_15.csv from the [archive paper's electronic supplement](https://iopscience.iop.org/article/10.3847/PSJ/ac87af#psjac87affn6), folder Electronic_Supplement/CalibrationFiles, in the local .raw directory. The scripts verify both file digests, download small waveform windows from the same XA service and record SHA-256 checksums. The original and wider selections use separate tables.

```sh
python3.12 -IBS receipts.py --check
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B injection.py
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B band.py
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B switches.py
git diff --exit-code -- injections.csv extended.csv band.csv switches.csv
```
