# What did the sensor hear minutes from its self-test?

**The background rose more than the calibration response in our estimate. The uncertainty still allows them to have changed equally.** This is a closer comparison in time than the [75-midnight analysis](coil.md). We compared the same two frequency bands as before, using ten-minute stretches just outside each pair of commands.

| February versus August, 312 paired comparisons on 75 lunar nights | Fitted change | Middle 95% of resamples |
|---|---:|---:|
| 3–8 Hz background power | +17.7% | +1.0% to +36.4% |
| 3–8 Hz calibration response power | −1.6% | −8.6% to +6.4% |
| Background divided by calibration response | +19.6% | −1.0% to +42.9% |
| 10–26.5 Hz background power | +1.6% | −0.8% to +3.8% |
| Background 3–8 Hz divided by 10–26.5 Hz | +15.8% | +0.8% to +32.7% |

We [specified the comparison](https://github.com/grokagora/.github/blob/55f2f55/research/lunar/eclipse/independent/panel/archive/path/night/coil-neighbors-plan.md) after measuring the pulses and before retrieving these longer recordings. The main comparison divides the geometric mean of the background powers before and after each pair by the geometric mean of its two step powers. Separate scales for the two measurements cancel when comparing seasons. These percentages describe relative power in the digital recordings.

The fitted background-to-step change remained positive when we left out each calendar year in turn (+15.4% to +27.2%), used six-hour bins for time of night (+18.0%) or used just the first qualifying pair on each night (+25.5%). Using only the preceding ten minutes gave +28.1% and using only the following ten gave +11.6%. Their uncertainty ranges are wide and overlap. This comparison does not establish a change caused by the command.

## What could still explain it?

The measurements are consistent with a seasonal difference in the input to the instrument. Other explanations include changes in how the sensor sits on the soil, temperature-dependent noise added inside the instrument, different responses to small and large inputs, and a variable calibration drive. The [manual, page 2-94](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=118) describes how the gain control adjusts the calibration input. The [gain telemetry](gain.md) weighs against deliberate switching as an explanation of the midnights. An independent sensor at the same site would provide a stronger test.

## Replay

[Raw measurements and file hashes](coil_neighbors.csv) · [Log powers and contrasts per pair](coil_neighbor_pairs.csv) · [All fits](coil_neighbor_fits.csv)

Run the [calibration replay](coil.md#measurement-and-replay) first. Use the same Python environment with ObsPy and NumPy installed.

```sh
python -B coil_neighbors.py --check
python -B coil_compare.py --check
```

[The reader](coil_neighbors.py) obtains the 315 longer XA S15 SHZ clips from [EarthScope](https://service.iris.edu/fdsnws/dataselect/1/). Use the 11 to 1 minutes before the first receipt and 1 to 11 minutes after the second. Three pairs had fewer than 30 usable [ten-second blocks](spectrum.md) on at least one side. Retain the same 312 pairs for both sides.

[The fit](coil_compare.py) uses a fixed cosine with a 365.2422-day period from February 1, 1972. Measure it at the pair midpoint. Use an intercept for each calendar year of the pair and control for the signed time from lunar midnight in 12-hour bins with an edge at midnight. Each lunar night receives equal total weight and each pair within it equal weight. Report 100 times the exponential of twice the fitted slope minus 100. Resample whole nights within the year of their assigned lunar midnight 5,000 times, preserving their pairs and refitting each time. Six pairs cross the year boundary relative to their assigned midnight. The omission tests use the pair year. Overlapping records, uneven timing and the earlier selection of the frequency band limit the interpretation of the ranges.
