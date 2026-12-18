# Ten minutes of the Moon, two ways

**Ten seconds every six minutes gave a better estimate of the full six hours than taking ten consecutive minutes.** The distributed schedule won in all 147 eligible windows when we took the median error across the available starting positions in each window. On individual trials it won 4,533 of 5,173 comparisons (87.6%), with one tie.

![Ten minutes in one stretch versus distributed through the night. The median error across schedules was smaller in every test window.](spacing.svg)

[Plan fixed before retrieving the new recordings](sampling-test.md) · [All windows](sampling.csv) · [Summary](sampling_scores.csv) · [Individual trial results](singles.csv) · [Original quiet-end study](quiet.md)

## What was new

The [central ten-minute excerpt](quiet.md) had produced unstable estimates in three parts of each lunar night. We fixed a new test using windows centered one Earth day before and one day after the 76 original lunar midnights. These native recordings were new to this comparison. We had seen half-hour summaries from the same years, including parts of these dates.

We wanted the same number of samples to tell us more about a six-hour recording. For each schedule we used 60 ten-second blocks out of 2,160. Each has 36 possible disjoint versions. Continuous version zero takes the first ten minutes, version one the next ten minutes and so on. Distributed version zero takes the first ten seconds of every six minutes, version one the next ten seconds of every six minutes and so on.

Both estimate the median of the full window. Error is the absolute natural logarithm of the estimate divided by the reference, so equal multiplicative errors in opposite directions count alike. Our target was to win in two thirds of eligible windows on each side.

| New window | Eligible | Distributed wins by window | Continuous error | Distributed error |
| --- | ---: | ---: | ---: | ---: |
| One day before | 73 / 76 | 73 | .0992 | .0182 |
| One day after | 74 / 76 | 74 | .0935 | .0169 |
| Combined | 147 / 152 | 147 | .0953 | .0177 |

These are medians across windows of the median errors across paired versions. The distributed error was about 81% smaller overall. The largest distributed window error (.0384) was below the smallest continuous one (.0456). The same rule also won in all 147 windows for the 10th percentile. Each estimate uses part of its own reference. The 147 windows come from just 76 lunar nights and are not independent trials.

## What about the year?

Each of the [36 distributed versions](schedules.csv) gave a positive fitted February contrast at each new offset. The median-based estimates ranged from +6.0% to +10.0% one day before midnight and +3.9% to +7.0% one day after. Continuous versions gave −1.4% to +14.6% and −7.2% to +18.0% respectively. Each fit used only dates eligible under both schedules for that version.

## Stronger controls

The [follow-up](singles.py) compared individual estimates and added two randomized schedules after inspection. The evenly spaced version beat 60 randomly selected blocks in 3,136 of 5,283 comparisons (59.4%). Against one random block in every six minutes it won 2,782 of 5,288 (52.6%). The large gain comes from covering the whole interval. The evidence for a special advantage of exact periodic spacing is weak.

For each randomized control we partition all 2,160 positions into 36 groups using a fixed seed, keeping the six-minute groups intact for the second control. These are sample counts. The replay still retrieves and processes the complete files to measure error. It establishes neither an end-to-end speedup nor any advantage over a person choosing a sampling schedule.

## Replay

From this directory, the [sampling script](sampling.py) uses nominal block midpoints and leaves holes empty. Require 1,080 surviving ten-second blocks for the full window and 30 for each estimate after the [same screen](quiet.md#replay). Compare versions by their index. The first replay after the quiet-end study retrieves 152 more six-hour files. The [chart](spacing.py) shows eligible windows in chronological order.

```sh
uv run --python 3.12 --with numpy==2.5.5 --with obspy==1.5.2 python -B sampling.py --check
uv run --python 3.12 --with numpy==2.5.5 --with obspy==1.5.2 python -B singles.py --check
python3.12 -IBS spacing.py
```
