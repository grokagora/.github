# A four-watt heater fits Apollo 15’s eight-minute cycle

**A thermometer inside Apollo 15’s ion detector followed the station’s power cycle on six fresh recordings.** The size of the power change also fits the detector’s four-watt heater. This strengthens the case for a local hardware source of the [eight-minute cycle](shunt.md). The annual change in the seismometer still needs an explanation.

![One power cycle averaged over six recordings. The fourth thermometer follows the change in station load. The other five thermometers vary little.](side.svg)

## A prediction on unused tapes

We first compared all six temperature channels of the Suprathermal Ion Detector Experiment (SIDE) on 12 lunar midnights. Channel 4 stood out. The [Apollo 15 equipment drawing](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=163) places that thermometer on the right of module 100 and an operating heater on its left. The thermostat is on module 900.

Before reading six additional tapes, we predicted that channel 4 would have the largest fitted oscillation at the power monitor’s period and that the two fitted peaks would fall within one minute of each other. We used the day before midnight in alternate months from March 1976 through January 1977.

| Windows | Amplitude of channel 4 | Largest amplitude among the other five | Delay of channel 4 |
| --- | ---: | ---: | ---: |
| 12 original | 0.59–0.71 counts | 0.18 | 12–19 s |
| 6 additional | 0.59–0.65 counts | 0.057 | 11–20 s |

[Both predictions held on all six tapes](side.csv). These are separate recordings of the same lunar nights. The delay compares fitted peaks in raw codes. It does not measure how fast heat traveled. The thermometers have different sensitivities, and an electrical disturbance could affect a temperature channel.

## A switch and a scale check

On March 12, 1977, the station [received octal command 053](side_cutoff.csv) at 16:06:48.829 UTC. The detector’s frame counter went from 89 to zero. Command 054 cut standby power 75 seconds later. All 1,490 counter readings in the next half hour were zero. The shunt monitor dropped from a median code of 153 to 132. The full eight-minute swing was already absent in the preceding half hour, so this transition cannot demonstrate that the command stopped the cycle.

Two days later controllers [briefly powered four experiments in standby](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=67). We recovered all eight switches. For each of the three reported nonzero loads, we scaled the [observed code change](side_power.csv) to the [four watts specified for the operating heater](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Final%20Rep_ALSEP_SIDE_CCGE_Vol%201.pdf#page=92).

* The predicted change was 15.1–15.8 counts using a common baseline, or 14.3–15.2 using the nearest off intervals.
* The middle half of the shunt readings spanned 14–15 counts on each additional recording.

The scale is approximate. Each standby test has two shunt readings. Even the magnetometer test with no reported power change moved 1.5 counts. The reported powers may share telemetry with this comparison. There is no direct record here of the thermostat contacts.

## Replay

[Code](side.py) · [Additional tapes](side_tapes.csv) · [Averaged cycle](side_cycle.csv) · [Plot](side_plot.py)

Use the [previous scan selection and period search](shunt.md#replay) on AE-5. Take up to three hours either side of each center, using only the listed tape per new window. Decode the [six thermometer channels](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=116) in even-frame word 31 when the SIDE counter in word 15 modulo 32 is 2, 4, 6, 11, 12 or 22. Require advances by one modulo 128 on both sides at the same receiver, 1.18–1.24 seconds apart.

Clip AE-5 within 22 counts and the six thermometers within five counts of their respective medians. Fit a constant, linear trend, sine and cosine at the AE-5 period. Report the sinusoid’s amplitude and signed peak delay. The figure centers each clipped channel on its mean, averages it in 24 bins starting at the fitted AE-5 minimum and gives each of the six dates equal weight.

Use [accepted commands](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB_Chg1-red.pdf#page=157) in word 46 and the [Array A-2 assignments](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB_Chg1-red.pdf#page=173). Compare median shunt codes during standby with the median outside all four tests, including one minute before and after the sequence, then with the immediately adjacent off intervals.

After the shunt replay, use `--cache DIR` for existing tapes and optionally `--event-cache DIR` for the eight additional segments.

```sh
uv run --python 3.12 --with numpy==2.5.5 python -B side.py --check
python3.12 -B side_plot.py --check
```
