# Three minutes of quiet at Apollo 15

**Something in Apollo 15’s seismometer recording repeated every 3.56 seconds for hours. On September 22, 1971, the pattern disappeared when the station received a command to change power to a leveling motor. It returned with the next command to that motor, 179.924 seconds later.**

![Five minutes of the actual range of the short-period signal at Hadley, showing a three-minute pause between Z motor power commands](leveling.svg)

[Follow the four-pulse pattern](servo.md) through planned leveling and a second accidental activation in 1975. [What Apollo engineers already knew](prior_leveling.md)

The equipment was in an unusual state. A [mission report filed two days later](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=256) says a stray command had switched on a **different** motor the previous day. The team noticed that motor at 15:35 GMT and switched it off eight minutes later. The three-minute pause happened about 100 minutes **before** they noticed it.

## The mistake that led here

We were testing whether the size of the fluctuations could [tell two parts of the lunar night apart](dial.md). A late recording on September 22 looked wildly early. From 10:30 to 11:30 UTC, moving a copy of the signal by 189 sample slots, about 3.56 seconds, gave a correlation of **.9944**. The next highest among [882 usable hours](excursions.csv) was .3491. We chose the lag after inspecting the odd waveform. The lag describes how often the shape recurs, not a measured motor speed.

We followed that recording through the rest of the morning. From 04:00 until the first switch, every one of [648 intact blocks of 90 frames](leveling_series.csv) had a correlation above .977 at that lag. Each block spans about 54 seconds. There are gaps, and the rhythm was already strong several hours before the pause. It did not spring up at full strength with the accidental command the previous afternoon.

## Could someone else find the pause without the command times?

We gave the Hadley Instrument Grok bot the station, channel, date and the initial hour with the 3.56-second rhythm. We withheld the command times and the motor hypothesis. It independently identified the accidental X event in the operations report. From the public waveform it estimated the drop at **13:53:20** and the return at **13:56:18 UTC**. Both estimates fall within two seconds of the Z receipts on tape. It correctly noted that the X switch times alone did not fit. The bot used one-second changes in standard deviation after interpolating missing slots. Our tape measurements keep only valid pairs. These methods read the same underlying station record.

The bot also reported a slower repetition the previous evening. We checked [four ten-minute sections of the original tape](leveling_tempo.csv). The best repeat was roughly **5.1 seconds at 21:30 UTC** on September 21, **3.9 seconds at 00:00 UTC** on September 22 and **3.56 seconds at both 10:30 and 11:00 UTC**. The first estimate is less stable. These snapshots do not establish that the speed changed continuously.

## What the station sent back

The archive stores remote command receipts alongside the seismometer readings. The [Apollo 15 handbook, pages 5-20 to 5-22](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=72) identifies 070 as X motor power and 072 as Z motor power. Each reverses its previous power setting. Command 076 changes the heater mode. Codes are octal. Times below come from the telemetry frames, without a correction for radio travel time.

| UTC on tape | Command | Change between adjacent readings, before → after | Correlation at 189 slots, before → after |
|---|---|---:|---:|
| Sep 21 16:59:32.869 | 070 · accidental X activation | 0.30 → 1.00 | −.020 → .633 |
| Sep 22 13:53:18.508 | 072 · Z power | **18.83 → 0.69** | **.995 → −.132** |
| Sep 22 13:56:18.432 | 072 · Z power | **0.79 → 19.15** | **.003 → .951** |
| Sep 22 13:57:33.299 | 076 · heater mode | 18.34 → 5.42 | .969 → .162 |
| Sep 22 15:36:13.273 | 072 · Z power | 0.44 → 0.44 | −.113 → −.210 |
| Sep 22 15:43:48.516 | 070 · X switched off | 0.37 → 0.37 | .018 → .144 |

The first Z command coincided with a **96.3% fall** in the root mean square change between adjacent valid readings. The second coincided with a 24-fold rise. These are digital counts. The figure shows the minimum and maximum in each telemetry frame. The percentage comes from the adjacent changes in two roughly 30-second windows.

The station's three other seismic components also weakened at the first command and strengthened at the second. The first horizontal channel fell from 80.45 to 17.21 counts and went from 0.39 to 85.71 at the return. The channels share hardware and do not give independent confirmation of ground motion. [At the same UTC hour](leveling_sites.csv) as the original 10:30 recording, Apollo 14 had a correlation of just .0174 at lag 189. The Apollo 12 short-period file contained only missing readings.

[Every comparison](leveling.csv) · [Data behind the figure](leveling_trace.csv) · [Instrument status](leveling_status.csv)

## Would another pair of times fit as well?

We kept the separation at 298 frames and moved the pair through uninterrupted sections of 23½ hours of telemetry. For each placement, divide the smaller of the two outer readings by the larger of the two inner ones. A strong fall followed by a strong recovery scores high.

* Among 127,782 eligible placements, the largest ratio, 23.84, occurred **on the first Z command frame**. Outside the entire event including its measurement windows the highest was 4.61.
* [All 18 choices of window and gap](leveling_scan.csv) placed the strongest match within five seconds of the command. These placements overlap. We chose the event, separation and comparison after seeing the recording. The ranking is descriptive and cannot supply a chance probability.
* From 16:00 to 18:00 on September 22, after X was off, the station recorded another 12 Z commands. None of the 24 surrounding readings exceeded 0.74 counts. Z commands alone do not generally cause a large response. The later instrument settings also differed.

## Did it happen on other dates?

We looked for other Z power commands in gaps of one to 48 hours between X commands, separately in each of the two published command files. Those limits include the 22¾ hours around the known incident. We chose them after finding the event. We sorted the clean receipts by time and removed duplicates. A gap does not establish whether X was on.

The [comparison](leveling_controls.csv) found 69 Z receipts in 21 gaps. For 65, both half-minute windows had sufficient data. Of the 130 windows, the two strongest correlations at 189 slots were just before the first September 22 switch and just after the second. The next highest was .662. Other commands produced even larger changes in amplitude. It is the regular shape that makes the September pair stand out.

When we allowed the repeat time to vary, two other episodes stood out. These are exploratory leads.

| Z commands in UTC | What happened |
|---|---|
| August 1, 1971 at 02:47:08 and 02:48:32 | **A rhythm appeared between commands** instead of disappearing. The first and last 30-second samples inside the pair had correlations of .991 at 217 and 218 slots, about 4.1 seconds. There were other switches nearby. |
| May 17, 1973 at 13:04:49 and 13:05:44 | The reading rose from 2.33 to 29.91 counts after the first command and fell from 28.09 to .95 at the second. A repeat near 3.26 seconds was strong initially, then weaker. The two inner samples overlap. |

A regular signal can appear in more than one operating episode, with different periods and directions. These shorter examples do not reproduce the hours of regularity on September 22. We cannot use the period alone to identify the moving part.

## What can explain it?

The strongest inference is an equipment-related disturbance. A [1971 engineering investigation](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000670487.pdf#page=25) describes a shared current limiter for all three motors and the sensor heater. Under full heating demand a motor could receive power yet be unable to turn. Engineers [already used short-period recordings to look for drive pulses](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000670487.pdf#page=11) and [discussed using the Z circuit for warmth](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000670487.pdf#page=28). They distinguished motor power from physical steps.

The [September 17 report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=251) describes an intention to keep Z powered during the night. The surviving command history does not securely establish which of the two later commands turned Z on. We report the direction of the signal change only.

The [status channels](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=106) add an important complication. Automatic heating was enabled throughout the pause. The short-period calibration circuit was on at the status readings surrounding both Z commands. It had been off throughout the original 10:30–11:30 recording with the same rhythm. Its status changed around 12:48, well before the pause. A heater command about 75 seconds after the return coincided with another loss of regularity. Neither motor rotation, electrical interference nor a particular heater interaction can be isolated. This episode supplies no evidence for a new kind of moonquake or a cause of the [annual pattern](README.md).

## Replay

Run from this directory after [retrieving the timing clips](dial.md#replay) and the [published command supplement](calibration.md) with cvtfp_15.csv in the local .raw directory. The [reader](leveling.py) checks file hashes for [JAXA PSE tape 52](https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/pse.a15.1.52) and [tape 53](https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/pse.a15.1.53). It checks the accepted word 46 receipts against the supplement. The original hour agrees with the EarthScope XA copy in all 190,800 slots, including 166,950 nonmissing values. These are two encodings of the same transmission. The operations report provides separate evidence for the accidental X event.

For the table take 50 intact frames per side. Omit the command frame and the nearest four frames on each side. Each side gives 1,200 valid adjacent pairs. For the other three components use the same frames, exclude pairs touching a digital limit of 0 or 1023 and require at least 100 valid pairs. For autocorrelation require both end samples present and compute Pearson correlation. For each ten-minute period estimate, maximize the valid-pair correlation over lags from 133 to 318 slots. Then search within five slots of five times that lag and divide the winning lag by 265 to express the mean period in seconds. At 10:30 and 11:00 the five-cycle peak was 943 slots with correlation .997. For the scan start September 21 at 16:30 and stop September 22 at 16:00. Vary width over 25, 40, 50, 60, 75 and 90 frames, and the omitted margin over 2, 4 and 8 frames. For the additional two hours check all Z commands separately.

The [wider comparison](leveling_controls.py) also needs cvtfw_15.csv from the same supplement. It uses XA recordings at nominal UTC rather than exact tape frames. Take seconds −33 to −3 and +3 to +33 around each clean Z receipt. Require a single trace with at least 1,589 slots, some variation and 1,000 adjacent valid pairs per window. Report the correlation at 189 slots and the largest correlation among lags of 133 to 265 slots (about 2½ to 5 seconds). Neighboring commands can share data. The wider search favors high correlations and is useful for finding examples only.

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B leveling.py --check
python3.12 -IBS leveling_plot.py --check
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B leveling_controls.py --check
```
