# Apollo 15 recorded its own leveling system

**A rhythm in the Apollo 15 seismometer had four beats. In one hour every beat rose or fell the same way as the one four places earlier.** Two commands to the vertical leveling motor bracketed a [three-minute silence](leveling.md). Four years later, during a different motor incident at the same station, we found four more pauses. Each time, the instrument’s level reading was passing through the same narrow range.

The strongest explanation is that the leveling drive set the rhythm. The tapes leave two ways it could have reached the sensor. Electrical pulses could leak into the recording, or the drive could shake the instrument. Both could happen together. We have no direct record of shaft rotation. [Engineers already knew to look for drive pulses in seismic data](prior_leveling.md).

## Four pauses in 1975

![The X reading climbs four times through the same band as the short-period signal goes quiet. The fast returns remain loud.](servo.svg)

During deployment, Mission Control watched a slow electrical reading that told them how far the instrument was from level. The [Apollo 15 plan, p. 30](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%2353%20-%20Mission%20J-1_Apollo%2015_SciOpsSupportPlan_Final_060171.pdf#page=38) told them to switch off the X motor within five microradians of center. That gives us a comparison written before the mission.

On November 16, 1975, the [original tape](https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/pse.a15.9.146) shows a command for X motor power at 16:58:14.783 UTC. The short-period changes rose from 0.565 to 28.063 counts. Before a filter command at 18:02:58.629 we detected 3,344 large slopes and just four gaps longer than three seconds. No Z power receipt appears between the X commands.

| Last pulse UTC | Next pulse UTC | Gap | First to last X reading inside gap |
|---|---|---:|---:|
| 17:05:45.860 | 17:07:35.344 | 109.5 s | 420 → 607 |
| 17:24:03.514 | 17:25:50.527 | 107.0 s | 424 → 606 |
| 17:42:12.471 | 17:44:02.144 | 109.7 s | 419 → 606 |
| 18:00:23.648 | 18:02:12.056 | 108.4 s | 422 → 607 |

The X reading rose at every sample inside each pause. All four slow upward crossings were quiet. The four fast downward crossings were loud. This distinction matters because a single reading near center cannot explain a pause on its own.

The setup tolerance corresponds to approximately 406–617 digital counts. Of 408 X measurements inside that range, 350 had no pulse within 1.5 seconds. **All 2,808 measurements outside it had a pulse nearby.** The same numerical range on Y gave only 88 quiet readings out of 595 inside. These counts describe four passages through the band. Neighboring measurements are dependent. The 1.5-second rule and comparisons were chosen after seeing the pauses. The manual gives a human shutdown target. The automatic controller’s threshold remains unknown.

For slow changes, the nominal X equivalent in microradians is `(count − 511.5) × 0.047345`, assuming midscale zero. This uses [0.5 volt per arcsecond](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=107) and [204.8 counts per volt](https://link.springer.com/article/10.1007/s11214-020-00709-3). Feedback, clipping and rapid changes limit physical interpretation. We did not apply that conversion to Z.

**An unresolved clock discrepancy.** The [weekly report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=355) places an accidental X activation at 17:08 GMT and shutdown at 18:07. It mentions technical trouble and no verification word at activation. The tape has X receipts at 16:58:14.783 and 18:12:58.745. The receipt at 18:07:23.670 is [153 for a different experiment](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=68). The signal had weakened before the second X receipt. We used tape times throughout without forcing agreement with the report.

[Pauses](leveling_pauses.csv) · [Crossings](leveling_crossings.csv) · [Time and range sensitivity](leveling_band.csv) · [Command receipts](leveling_commands.csv) · [Pulse groups](leveling_signatures.csv) · [Frame data](leveling_position.csv) · [Station readings](leveling_hk.csv) · [November repeat times](leveling_x1975.csv)

## Was it mechanical or electrical?

The [flight manual, pp. 2-101–102](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=125) describes an automatic controller. The farther the instrument is from level, the greater the correction it requests. The motor circuit receives electrical pulses whose width and polarity depend on the error. A signal in the short-period sensor can therefore reveal activity in the drive even when we cannot tell whether the motor advanced.

Three tests narrow the possibilities.

1. **Did the recorder simply copy the sign of the error?** Before the 1975 filter command, strong pulses with X below 413 included 476 rising and 484 falling slopes. Above 608 we saw 699 rising and 617 falling. After the command, above 608 we saw 221 rising and 220 falling. After scaling out sign and size, median pulse shapes above and below the band correlated at .995. This contradicts a direct mapping of error sign to pulse sign. Electrical switching downstream and mechanical reactions could both produce reversals. [Sign and shape measurements](leveling_polarity.csv)
2. **Did the short-period record simply copy the long-period X samples?** Near 01:11:32 UTC on September 22, 1971, the long-period X seismic channel stuck at zero for 167 samples, about 25 seconds. The short-period rhythm continued, with correlation .990 at a delay selected before the clipping. The slow X feedback channel is a separate measurement. [Clipping check](leveling_rail.csv)
3. **Did the heater matter?** The [engineering analysis, p. 25](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000670487.pdf#page=25) says the motors and sensor heater shared a current limiter. Full heating demand could prevent rotation. Two heater commands in September coincided with the Z feedback returning toward center from opposite directions and the pulses dying away. In November 1975 the sensor temperature instead read off-scale high in daylight. A heater-only explanation has difficulty accounting for both episodes. The available readings do not measure instantaneous current through the motor.

| September 22 UTC | Command | Z feedback before → after | Short-period changes before → after |
|---|---|---:|---:|
| 13:53:18.508 | Z power | 841 → 841 | 18.83 → 0.69 |
| 13:56:18.432 | Z power | 841 → 844 | 0.79 → 19.15 |
| 13:57:33.299 | Heater mode | 846 → 494 | 18.38 → 0.56 |
| 17:11:19.514 | Heater mode | 413 → 526 | 13.59 → 0.53 |

The [Z comparisons](leveling_brackets.csv) and [longer guard check](leveling_shifts.csv) use different windows. The Z comparisons in this table skip four frames on each side of the receipt. The [heater comparisons](leveling_heater.csv) skip 17 to let a transient pass. Both use 50 frames on either side. The first heater result with the shorter guard was 18.34 → 5.42. Among 47 heater receipts before 18:00, 25 were isolated from other commands by at least 67 frames on each side. The two shown are the only isolated cases with a preceding score above 0.67. The later case followed the reported X shutdown. Command 072 toggles Z power. The starting state remains uncertain.

A decisive test would pair the seismic recording with motor current and an independent measure of shaft motion, or compare the same drive on a test unit with the rotor free and restrained. We found neither measurement for this event. A stalled drive could still exert torque.

## Did the same pattern appear during deliberate leveling?

Yes, with a different order of rising and falling slopes. The [July 31 deployment log, table 2-3](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000670487.pdf#page=10) places the switch to automatic Z leveling at 22:34:07. The [tape](leveling_july.csv) has the mode command at 22:34:07.268. The Z reading came back on scale around 22:46. We compared the direction of each detected slope with the one four earlier.

| Interval in 1971 UTC | Matches | Observation |
|---|---:|---|
| July 31, 22:25–22:26 | 31 / 57 | Before Z power |
| July 31, 22:28–22:33 | 168 / 321 | Forced drive |
| July 31, 22:35–22:46 | **719 / 730** | Automatic drive, typically two up and two down |
| July 31, 22:46:30–22:47:30 | 28 / 59 | Z back on scale |
| September 22, 10:30–11:30 | **4,043 / 4,043** | One up and three down, EarthScope XA hour |
| September 22, 17:09:10–17:11:10 | 34 / 34 | Two up and two down, much slower |

In these comparisons, each match refers to the direction of a recorded slope. It cannot tell us the direction of motor rotation. The September morning pattern repeats about every 3.56 seconds. Its individual pulses were typically 47 sample positions apart, about 0.89 seconds. In the 03:00 hour one slope changed sign relative to its predecessor four places earlier, near 03:28:59.620. The spacing stayed regular and there was no command receipt that hour. In 1975 there were 3,036 matches in 3,324 comparisons that did not cross a pause.

The Grok bot Hadley Instrument’s independent grouping did not recover a clean July pattern. Our July result depends on separating dominant slopes from secondary peaks. Shortening the minimum spacing from 36 slots to 24 lowers agreement from 719/730 to 645/789. Counting all July detections as motor steps would give 1.11 per second, above the log’s nominal one per second. We found no design document specifying four motor phases. The four-part pattern is a feature of the recording.

The September X feedback stayed between 573 and 597 in the morning hour while Z was far off center at 831–844. The 1975 X threshold cannot explain every case. The controls support a common leveling system with different active axes and operating conditions.

[Window comparisons](leveling_reference.csv) · [Spacing and height sensitivity](leveling_pattern.csv) · [Earlier change](leveling_change.csv) · [Individual slopes](leveling_change_detail.csv) · [Other Z commands](leveling_pattern_controls.csv)

## How we checked

We used nominal 53 Hz short-period slots without filling missing values. We measured the signed difference over two slots divided by two and located peaks of absolute slope at least 10 counts per slot, separated by at least 36 slots. The strong-pulse comparison raised the threshold to 40. For shape comparisons we centered a 41-slot window on each peak, subtracted its first eight slots’ median, divided by its signed slope and compared median shapes. These are exploratory choices.

The [raw reader](leveling_replay.py) checks file hashes, station headers, quality flags, synchronization and frame counts. The September XA hour matches the [original telemetry](leveling.md#replay) slot for slot. Selecting whole frames by their start time changes the edges slightly and yields 4,042/4,042 matches. Two frame intervals in that hour are 579 and 628 ms with continuous counters. The [reference scan](leveling_reference.py) allows up to 30 ms of timing variation there and 15 ms elsewhere. The graphic uses the X feedback word and the root mean square of eight frame scores per bin. Frame scores measure adjacent valid short-period differences in counts.

We also fitted four harmonics of the local short-period phase from 04:00–09:00 on September 22 and tested from 09:00–13:53. The [fit](leveling_phase.csv) reduced squared error in contemporaneous changes over a no-change baseline by 99.3% for X feedback, 61.8% for Y and 79.4% for Z. It did little for station voltages, temperature or shunt readings. These channels share hardware. Phase agreement cannot establish which one drove the others.

Run the [original replay and control downloads](leveling.md#replay) first. Use the same Python environment with NumPy, SciPy and ObsPy. The first two commands below retrieve the additional [July 1971](https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/pse.a15.1.1) and November 1975 tapes if needed.

```sh
python -B leveling_replay.py --check
python -B leveling_reference.py --check
python -B leveling_1975.py --check
python -B leveling_polarity.py --check
python -B leveling_phase.py --check
python -B leveling_pattern.py --check
python -B leveling_change.py --check
python -B leveling_heater.py --check
python -B leveling_pattern_controls.py --check
python -B servo_plot.py --check
```

[What was already known](prior_leveling.md) · [The three-minute pause](leveling.md) · [Separate test of the yearly signal](crossover.md)
