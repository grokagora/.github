# Did the seismometer change gain at night?

The short-period gain indicator was in its **0 dB range for 26,744 of 26,746 readings** across all 76 midnight windows. Every window's median falls in that range. The accepted commands we recovered include 16 short-period calibration commands (octal 065) and no gain steps (067). The evidence weighs against commanded gain changes as the cause of the annual pattern. It cannot exclude changes in sensor response or electronics.

The [two exceptional counts](gain_exceptions.csv), both on February 18, 1977, were 132 and 68. Each differs from the night's median of 4 by a single bit. The first is outside the defined ranges, the second is in the −10 dB range. The preceding and following accepted readings are in the 0 dB range. A brief change cannot be excluded.

## Calibration is a separate control

The [Apollo 15 frame map](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEPTapeDescription.pdf#page=182) assigns AL-7 to word 33, frame 54 and [AL-4 to frame 68](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEPTapeDescription.pdf#page=183). The [instrument manual](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=378) gives four octal count intervals. AL-4 indicates 0, −10, −20 or −30 dB. AL-7 indicates both calibration circuits on, long-period only, short-period only or both off. The calibration circuit applies a [voltage step to a coil](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=118). The gain control also adjusts the calibration input. A calibration pulse by itself cannot establish the gain setting.

[AL-7](gain.csv) provides 26,768 observations. For each night, take the fraction indicating short-period calibration on. Remove its linear association with both the February cosine and log nightly RMS separately within each interval. The partial correlation is the correlation of the two residuals.

| Interval | Nights | Original r | Partial r |
|---|---:|---:|---:|
| Earlier | 9 | .725 | .485 |
| Development | 33 | .547 | .520 |
| Later | 34 | .671 | .666 |
| All | 76 | .615 | .609 |

The early test is sensitive to calibration status. Across the whole record, the association remains both in the 34 windows with less than 1% short-period calibration on (r = .561) and the 18 with more than 99% on (r = .697). Recorded states sample the window about once every 54 seconds and can miss short changes. Coverage is partial on some nights.

## Check the switches against the seismic waveform

[Twenty-three changes](brackets.csv) have five consecutive recorded states on each side and a 53–56 second gap between the last old and first new state. They occur on 22 nights. Two contain a received 065 command. The rest could include automatic pulses from the [station timer](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=71). We did not assign a specific cause to those transitions. Brief commanded calibration pairs generally fail the five-reading requirement.

Each bracket contains 90 consecutive telemetry frames. Subtract the bracket median from the short-period counts. Take the largest absolute five-observation running median without using the switch direction. All 23 [pulse estimates](pulses.csv) have the expected polarity, positive going on and negative going off. Magnitudes span 136–230 counts. This supports interpreting AL-7 as an actual switch. The pulse scale can vary and does not by itself explain the seasonal pattern.

We matched each pulse frame to a unique exact copy in the archived XA trace within 60 seconds, including 28 measured samples and four missing slots. These archives can share the same underlying telemetry. The match checks timing and decoding. The nominal XA frame times differ from the tape reception times by −0.114 to +2.686 seconds except for September 12, 1977, when XA is 14.764 seconds earlier. The peak timestamp approximates reception time by adding the zero-based slot divided by 53 to frame start.

An exploratory comparison uses four-minute spans on either side of the matched pulse, omitting one minute on each side. The median of the 23 on/off RMS ratios was 1.140. Fifteen were above one. The short spans, nearby transients and uneven coverage limit causal interpretation.

## Reproduction

Run these commands after retrieving the [midnight waveforms](midnights.csv) with `raw.py`.

```sh
python3.12 -B gain.py --check
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B pulses.py --check
```

The first script combines the 56 [temperature sources](thermal.csv) with [one more PSE file and 25 normal-rate work tapes](gain_tapes.csv) from [JAXA](https://data.darts.isas.jaxa.jp/pub/apollo/pse/). The additional files total about 784 MiB. To use a single existing telemetry directory pass `--cache DIR` to both scripts. The waveform cache remains beside `midnights.csv`.

The input manifest retains the inventory timestamps, including implausible end dates for pse.a15.4.113 and wtn.3.6. Neighboring tape dates identified those files. In both cases the decoded reception times and package identifier confirmed that they cover the target window. We accept an observation only when the receiver's current sequence of frames 1–5 spells 10011, timing agrees with the frame number and the immediately preceding frame is consistent. This local check avoids assigning identity from a whole-tape majority in poor reception. Overlapping receiver records within one second are combined only when they agree. The count columns in gain.csv report accepted observations. Coverage varies by window. The median gain and calibration comparisons are exploratory.
