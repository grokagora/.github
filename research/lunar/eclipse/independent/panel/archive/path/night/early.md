# Can ten minutes of ground readings tell which half of the lunar night it was?

**At the Apollo 15 station, a single cutoff correctly classified 136 of 146 usable ten-minute clips.** Each recording came from one of two points in the night, four and a half Earth days before local midnight or four and a half days after. We used the timestamps to select clips and check the answers. The rule saw only how much neighboring readings changed.

| Clip length | Correct early | Correct late | Correct overall | Missing or insufficient |
|---|---:|---:|---:|---:|
| 1 minute | 68 / 74 | 58 / 72 | 126 / 146 | 6 |
| **10 minutes** | **73 / 74** | **63 / 72** | **136 / 146** | **6** |
| 1 hour | 74 / 74 | 73 / 74 | 147 / 148 | 4 |

The [test specified before these downloads](clock_plan.md) called for 90% accuracy on **each** side at ten minutes. The late side reached only 87.5%. The hour check did better. Its [one mistake](clock_readings.csv) came in the hour centered at 23:00 UTC on November 25, 1976. Only 219 of about 360 possible blocks qualified. The one-minute and ten-minute clips are inside the hour and share data with it.

[See the closer test and the shorter sampling schedules](dial.md).

## Where the cutoff came from

Start with two six-hour windows ten Earth days apart, centered five days before and five days after each of [76 local midnights](midnights.csv). Two nights lacked enough data on one side. For the other 74, **the quietest early reading exceeded the loudest late reading**. The first six-hour score was at least .670 digital counts and the second at most .533 after rounding. We placed the cutoff at .60. Higher means early.

On all 74 nights the [midnight score](clock_merge.csv) also fell between the two. The median drop from the early to the late window was 42.7%. With five measurement times per night, 63 of 71 complete sets decreased at every step. The [quietest tenth](drop_scores.csv) also fell on all 74 nights. The upper tenth had exceptions. Rejecting blocks containing any jump above eight counts left 73 of 73 nights with a lower median.

Our [earlier numerical target](validation.md) came from daily summaries processed with a timing correction and interpolation. On the first nine nights preceding those summaries we predicted a drop on every night and a median late-to-early ratio of .39 to .59. All nine fell. The native ratio was .5934, just outside the target.

The new recording centers sit twelve hours closer to midnight on each side. Each new hour is at least eight and a half hours clear of the six-hour windows used to choose the cutoff. The years and station are the same and some times contributed to broader investigations. This checks a simple rule on separate intervals. It cannot date an arbitrary lunar recording or distinguish motion of the ground from changes in the sensor or electronics.

## What about the yearly rhythm?

The fall within the night is bigger than the February increase measured across nights. On 41 nights with daily summaries from three stations at their own local hours, the [typical drop](cross_scores.csv) was 49% at Apollo 15, 29% at Apollo 14 and 14% at Apollo 16. The stations have different instruments and surroundings. These daily summaries use [the earlier processing](README.md) and give a different size of change from the six-hour native comparison.

In 1975–77, predicting the ten-day log change using just the average drop from earlier nights gave a root mean square error of .0790. Allowing a dependence on modeled prior sunlight gave .1026. Using the change in the February cosine gave .0793. All use the same 27 qualifying later nights. [Moving the time origin](darkness_scores.csv) to the local sunset weakened the simple average's advantage over the calendar. No robust thermal explanation emerged.

## Replay

Run from the lunar midnight folder with the adjacent [native archive reader](raw.py) and [midnight levels](quiet.csv). Downloads use the [EarthScope XA archive](https://service.iris.edu/fdsnws/dataselect/1/). The two download scripts cache data in the ignored .raw folder. [Full six-hour scores](drop_native.csv) and [the classification results](clock_readings.csv) include file hashes.

```sh
for script in native_drop clock_merge clock_reading cross
do
  uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B "$script.py" --check
done
```

Split each continuous trace into 530-sample blocks. Compare adjacent valid samples only. Require 390 such pairs in each ten-second block and some change. Take the root mean square of differences within each block and the median across blocks. Require at least half the nominal number of blocks in each clip. Evaluate all qualifying clips at each length, even when the partner is missing.

The [cross-station replay](cross.py) uses the half-hour archives and [local time offsets](local_clock.csv). Require at least 24 complete half-hours per day and exclude eclipse dates and adjacent UTC dates. The [extra forecasts](adjacent.py) need the [solar exposures](illumination.csv) and use only pre-1975 measurements to fit each intercept and slope. Run with the same environment and --check. [Month-to-month forecast errors](pair_scores.csv) differed by less than 1% between the prior-light and calendar models. They predicted opposite signs on only one of 33 later pairs. The dates have been used in earlier analyses.
