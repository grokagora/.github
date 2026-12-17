# The gain change during Apollo 14's antenna visit

The strongest 30-second fall in the recorded 8–23 Hz signal during Apollo 14's second moonwalk coincided with a ground command. The vertical short-period seismometer lost 10 dB of gain, accounting for most of the fall. The largest rise after accounting for the three gain commands is near the commander's announcement that he was returning to the lander. The data support a timing comparison. The signal alone cannot identify a person, a particular footstep or the cause of the cell readings.

## Clocks and earlier observations

[The surface journal](https://apollojournals.org/alsj/a14/a14.clsout2.html#1345504) gives speech times in ground elapsed time. Adding the [range-zero epoch](https://www.nasa.gov/wp-content/uploads/2023/04/sp-4029.pdf#page=186) of January 31, 1971 at 21:03:02 GMT places the first [alignment report](https://apollojournals.org/alsj/a14/a14.clsout2.html#1345720) at 12:00:22 and the [return announcement](https://apollojournals.org/alsj/a14/a14.clsout2.html#1345947) at 12:02:49 on February 6. See speech.csv. Neither establishes the instant of arrival or departure. Telemetry uses ground-receipt tags with no fitted timing or light-time shift. The other crew member was also active.

A [contemporary operations report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=3) already describes instrument detections of crew activity and a signal improvement after antenna adjustment. The visit was identified during an exploratory 11:00–13:00 search that also examined the golf demonstration. The latter yielded no identifiable swings.

## Hardware audit

[ALSEP-MT-03, Table 2, B-14](https://ntrs.nasa.gov/api/citations/19710014816/downloads/19710014816.pdf#page=351) gives octal housekeeping count ranges. [Word 33 frame 68](https://ntrs.nasa.gov/api/citations/19710014816/downloads/19710014816.pdf#page=112) records the AL-4 short-period gain. [Console SOP 2-8](https://www.ibiblio.org/apollo/Documents/ALSEP_Console_Handbook.pdf#page=152) specifies one step per octal 067 through 0, −10, −20, −30 dB and back to 0. No gain parameter was fitted to the vibration data.

| Ground receipt UTC | Evidence | SP gain |
| --- | --- | --- |
| 09:28:27.478 | AL-4 decimal 166, octal 246 | −30 dB |
| 09:28:43.779 | 067, inferred intermediate state | 0 dB |
| 09:29:03.702 | 067 | −10 dB |
| 09:29:21.814 | AL-4 decimal 54, octal 066 | −10 dB |
| 11:59:41.530 | AL-4 decimal 54, octal 066 | −10 dB |
| 12:00:14.735 | 067 | −20 dB |
| 12:00:35.865 | AL-4 decimal 110, octal 156 | −20 dB |

All 331 AL-4 samples from 08:00 to 13:00 agree with the command sequence. The two morning commands occur within a single sampling gap. Long-period horizontal and vertical gain indicators remain at −10 and 0 dB respectively. All 331 AL-7 checks show both calibrators off.

Normalizing the one-second amplitudes to the initial −30 dB setting divides by 10 raised to the cumulative gain change in dB divided by 20. This adjustment cannot reverse clipping, quantization or changes in background noise. Seconds containing a gain command are omitted from normalized series. The 10-second raw amplitude changes across the two morning commands were +28.65 and −8.87 dB, close to the +30 and −10 dB settings.

## Descriptive contrasts

In contrasts.csv the 30-second windows bracketing the noon command exclude its mixed second. The geometric mean of one-second RMS falls by 13.02 dB. Accounting for gain leaves −3.02 dB, a ratio of 0.706. Omitting all seconds with ADC rail hits leaves 0.733. Three seconds before the command already failed the coverage check. At 12:02:50 the ratio is 4.239 with no gain change, or 4.083 after excluding rail-hit seconds.

The exploratory scan in ranks.csv uses adjacent 30-second windows requiring 24 valid seconds each. It includes the mixed second in the raw scan. Requiring all 30 seconds leaves no eligible split within 10 seconds of the noon command. The reported rank compares the strongest local contrast within 10 seconds of the previously observed split to the full [second EVA](https://www.nasa.gov/wp-content/uploads/2023/04/sp-4029.pdf#page=190), 08:11:15–12:45:56. A separate raw scan covers the day. The paired score divides a rise ratio by a fall ratio 120–180 seconds earlier. The scan limits were chosen after looking at the visit. The windows overlap heavily and their ranks have no discovery significance.

The normalized 8–23 Hz rise ranks first of 15,931 eligible EVA splits and remains first near departure after dropping rail-hit seconds. It ranks first at 14–23 Hz and 90th at 1.5–23 Hz. The normalized fall near the noon command ranks 1,537th in the primary band. The high paired score is driven mainly by the rise.

## Station tests

The separate 08:49–10:59 analysis used a rule recorded in eva2_freeze.md before inspecting those amplitudes. The ground times for the nine earlier stations are rounded to minutes. The Apollo 14 timeline repeats B2 when describing departure after B3. The test uses that departure for B3. Each stop is trimmed 30 seconds at either end and compared with 60-second travel segments separated from the scheduled stop by 30 seconds. A hit requires lower median log RMS than both flanks, with at least 80% valid seconds in each segment. The log margin is the smaller flank median minus the center median.

At the original gain settings six stops pass and 197 of 7,800 integer-second circular shifts including zero do as well. After gain adjustment Station A loses its apparent departure increase, leaving five hits and 347 equivalent or better shifts. This misses the six-hit target. Broader-band checks were secondary.

The rover transfer failed. Applying the same coverage rule to [Apollo 15](https://www.nasa.gov/wp-content/uploads/2023/04/sp-4029.pdf#page=217) and [Apollo 16](https://www.nasa.gov/wp-content/uploads/2023/04/sp-4029.pdf#page=245) left no usable stops. Removing recurring missing slots from the expected sample count gave two hits out of ten. The original rover plan missed Apollo 16 station 4 and used the time of departure for station 5 as its arrival. The revised table adds station 4 and uses 19:04:05 for arrival at station 5. This yields three hits out of eleven, with 33.2% of independent circular-shift combinations doing at least as well. The rover checks use raw counts.

## Reproduction

Run `uv run --python 3.12 seismic.py --rovers` from this folder to rebuild the seismic outputs. The script reuses the parent commands.py tape decoder and the [JAXA PSE file](https://data.darts.isas.jaxa.jp/pub/apollo/pse/p14s/pse.a14.1.1). It downloads checksum-pinned [EarthScope XA miniSEED](https://service.iris.edu/fdsnws/dataselect/1/) into .raw when absent. The two products share lunar telemetry. The script checks command changes against all AL-4 records and writes the instrument, one-second seismic, contrast, rank, stop and phase tables. Omit `--rovers` for Apollo 14 alone.

SHZ is sampled at nominally 53 Hz. Times are interpolated between ATT frame tags assuming 32 slots per frame. Missing samples are interpolated before a fourth-order Butterworth bandpass is applied in both directions. The original coverage rule requires 48 observed samples per second and rejects seconds near gaps of at least six samples or missing ATT frames. Rover sensitivity checks require 90% of expected samples after excluding slots missing in more than 99.5% of frames. Zero and 1023 are tagged as ADC rails. Blank amplitudes were excluded. The RMS units are digitizer counts.
