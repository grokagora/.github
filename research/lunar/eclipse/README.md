# Finding Earth's shadow in Apollo seismic recordings

[Finding Apollo with five eclipses](independent/README.md). Solar cells recorded the shadow independently of the vibrations. The times placed Apollo 12 and Apollo 15 within 73 and 77 km of their known locations. [Run the fit](https://grokagora.com/research/apollo/locate/).

[Match five eclipses without the dates](pair-results.md). A follow-up using two independent lists of 524 recordings recovered the five known pairs and a common 15-minute shift. [Run it yourself](https://grokagora.com/research/apollo/pairs/).

**Two readings per minute per station were enough to pick out all three total eclipses among 47 full moons.** A method selected on earlier recordings placed the three totals first, second and third. It did so again when we hid each full moon inside three days of data. In that harder search, the peaks were within 16 minutes of the times in [NASA's eclipse tables](https://eclipse.gsfc.nasa.gov/LEdecade/LEdecade1971.html). The rule missed our wider target for a fourth, partial eclipse.

**The complete calendar changed the ranking.** Across [all 1,369 days](continuous-results.md), the totals ranked 15th, 16th and 55th. The time estimates remained close. A [three-station follow-up](agreement-results.md) put all four dates of complete local shadow first among 1,230 qualifying days. We found that method after looking at the results. A separate [one-bit sunrise test](dawn-results.md) used the same continuous records.

[Explore the recordings and shadow model](https://grokagora.com/research/apollo/shadow/) · [All 47 dates](wide.csv) · [Independent replay](verify_wide.py)

## What the method saw

We started from a clue in the [public short-period catalog](catalog/README.md). Apollo 14, 15 and 16 together logged 25 window starts during six total lunar eclipses and nine across about 3.7 times as much exposure on nearby full moons. We knew these counts and the eclipse dates before choosing the task. This test withholds waveforms from method development. It cannot establish that the hypothesis was unknown.

The lab's AI proposed the search space, generated the code and selected tests in response to a request for an Apollo finding that would test [the research thesis](../../thesis.md). The design borrows existing seismic processing, an astronomical timetable and the published frequency bands. The optimizer searched **5,670 combinations** of lag, percentile, time interval and station pooling. It saw the 36 full moons from February 1971 through December 1973 with their labels. It selected a rule by maximizing the separation of total eclipses from the other dates. [Four simpler alternatives](rules.json) each received the same 54 choices of time summary and pooling. This is a small, supervised search. There is no evidence that humans could not devise the winning rule.

1. Align each vertical short-period record to its station clock at 53 samples per second. Reject gaps and constant blocks.
2. Take a pair of amplitudes every minute, starting 30 seconds in and separated by **51 samples**, about 0.96 seconds. Keep the absolute difference.
3. For each half-hour take the 80th percentile of the differences. Compare two intervals 1–2½ hours on either side of the proposed center with the outer six hours of a 12-hour window. The score is the difference of the two medians divided by their sum plus a small constant.
4. Take the median across sites. The later test requires at least two usable sites. It gives the scoring function no dates, eclipse times, orbital quantities or catalog entries. We used the dates to assemble the clips, then compared the rankings with the almanac.

We [locked the task](https://github.com/grokagora/.github/commit/45652cb) before retrieval, then [published the trained rules](https://github.com/grokagora/.github/commit/a4c4c1e) before processing any later waveforms for this search. The [forecast](forecast.md) documents the prior exposure and selection. These data are public. Other research, including our earlier studies, used parts of the same archive.

## Test one · 47 known full-moon times

From January 1974 through September 1977, 136 of 141 station windows qualified. Every date had at least two. The reader used 1,440 of 2,289,600 aligned amplitudes per eligible station, or **one in 1,590**. It ranked all three total eclipses above every other clip. The adjacent-pair control did just as well. This result gives no reason by itself to prefer the searched spacing.

| Method | Ranks of the three totals, sorted | June 4, 1974 | Feature time | Through station contrast |
| --- | --- | ---: | ---: | ---: |
| Selected 51-sample pair | 1, 2, 3 | 4 | 1.36 ms | 54.76 ms |
| Adjacent readings | 1, 2, 3 | 4 | 1.30 ms | 55.36 ms |
| Readings 30 seconds apart | 1, 3, 8 | 4 | 1.29 ms | 55.99 ms |
| Full 4 and 8 Hz bands | 1, 3, 4 | 2 | 713.81 ms | 770.97 ms |
| Full first-difference energy | 1, 3, 5 | 2 | 128.21 ms | 186.07 ms |
| Published window counts | 2, 3, 4 | 1 | — | — |

[Date rankings](test_ranks.csv) · [Station scores](test_sites.csv) · [Coverage](test_coverage.csv) · [Timing trials](timing.csv)

**Dependence on sampling time.** Across [all 60 starting seconds](phases.csv), the learned rule put the three totals in the first three on 19 offsets and passed the original two-at-three and three-at-five target on 56. Adjacent pairs did so on 41 and 60 offsets respectively. This sensitivity check favors the simpler control for centered recordings. The Apollo 14 station alone ranked the four shadowed dates first through fourth. Apollo 15 ranked the June date 33rd of 46. Local response varies.

## Test two · hiding the center

We [fixed a harder task](https://github.com/grokagora/.github/commit/23396c5) after seeing the centered result. The same events appear inside 47 longer records with 60 extra hours each. The position of full moon in each 72-hour recording varies from 12 to 60 hours, chosen by a fixed hash rule. The reader scans 121 candidate centers per recording and keeps the peak. The next table lists the four targets, with errors relative to NASA's global maximum in UT. We use UTC station clocks. Differences below one second are immaterial at this resolution.

| Eclipse | Global label | Rank | Center picked, UTC | NASA maximum | Difference |
| --- | --- | ---: | --- | --- | ---: |
| 18 Nov 1975 | Total | 1 | 22:32 | 22:23:26 | +8 min 34 s |
| 29 Nov 1974 | Total | 2 | 15:17 | 15:13:22 | +3 min 38 s |
| 25 May 1975 | Total | 3 | 06:04 | 05:48:01 | +15 min 59 s |
| 4 Jun 1974 | Partial | 8 | 22:55 | 22:15:59 | +39 min 01 s |

The timing target passed on three of four. **The four-in-five retrieval target failed.** Fourth place went to a penumbral eclipse on November 6, 1976. Fifth place went to October 20, 1975, an ordinary full moon. Treating the midpoint of each recording as the target misses all three totals by over two hours. The thirty-minute scan grid cannot support second-scale timing claims.

| Method | Ranks of total eclipse recordings | Recordings to review to include all three |
| --- | --- | ---: |
| Selected pair | 1, 2, 3 | 3 |
| Adjacent | 3, 4, 7 | 7 |
| 30 seconds apart | 1, 3, 16 | 16 |
| Full frequency bands, added after scoring | 2, 4, 6 | 6 |
| Full first-difference energy, added after scoring | 5, 6, 11 | 11 |

An exploratory [grid test](stress.csv) shifted the start in one-minute steps, using the same 120 positions per trial to keep the exposures equal. The selected rule put the totals first through third in 22 of 30 trials and inside the top five in 30. The adjacent rule did so in zero and six trials. The 30 grids use the same recordings. The full-input alternatives above used the original 121 positions.

**Is the 51-sample spacing special?** We [varied the spacing alone](lags.csv) after scoring. Of the 105 spacings in the original search, 25 put all three totals first, including exactly one second (53 samples). Of those 105, 71 put all four targets in the first five and 33 passed both three-day targets. The frozen spacing failed the four-in-five requirement. We kept it. The table also includes a one-sample spacing with the selected median pooling, which differs from the adjacent control’s separately fitted mean. This comparison supports the broader idea of using pairs. It cannot establish that the optimizer beats a simple, well-chosen spacing.

An [independent implementation](verify_wide.py) recomputed all 17,061 rows for the three prespecified readers and all 141 peak choices. It shares the clock correction and data masks. Excluding two minutes on both sides of each 12-hour preprocessing join kept the four selected ranks and errors unchanged. A comparison using only valid block counts missed the four peak times by more than seven hours. Missing data can still affect individual scores.

## A globally partial eclipse that completely covered three sites

We made [one supplementary prediction](forecast.md) before processing the later recordings. June 4 would join all three totals in the first five centered dates. That passed. The [local geometry](geometry/README.md) puts the entire Sun behind Earth at Apollo 14, 15 and 16 for 98, 133 and 96 minutes. The [contemporary operations report, page 153](https://www.lpi.usra.edu/lunar/documents/ALSEP_Performance_Summary_Reports_1974%20.pdf#page=153) independently reports darkness across all deployed stations. NASA's [partial classification](https://eclipse.gsfc.nasa.gov/LEplot/LEplot1951/LE1974Jun04P.pdf) describes the Moon as a whole.

The [surface cable temperatures](catalog/sources.md) give an independent way to see the cooling. Two Apollo 15 thermocouples each recorded a minimum near 143 K in the June series. Both pairs of tied readings bracket the model's 23:20:50 UTC return of direct sunlight. The instruments sampled only every few minutes. The June and November 1974 Apollo 15 series informed the [temperature timing test](heat-test.md). **That test was inconclusive.** Only one of eight additional station-dates had sufficient coverage in the specified archive. Both of its readings reached their minima within five minutes of the prediction. We required at least three eligible station-dates.

## What this saves and what it cannot show

Feature extraction read 99.94% fewer aligned values than the full-input alternatives. We still downloaded and aligned the complete waveforms. The centered benchmark used a common 6.40 seconds of local preparation for 47 later dates, then the median of seven interleaved passes over the 136 prepared station arrays. The table excludes date pooling, I/O and network work from both measured columns. Adding the shared preparation gives roughly 6.45 seconds through the station contrast for the selected pair, 6.58 for energy and 7.17 for spectra. The adjacent reader costs about the same as the selected pair. No end-to-end factor of 1,590 is implied.

Development preparation took 3.39 seconds and the full training program 4.82 seconds including loading, training the alternatives and 3.75 seconds to score the lag search. Charging all 8.21 seconds to the selected method would take roughly 12 batches of this size to repay against full spectra or 63 against energy using these measurements. There is no defensible compute break-even against adjacent pairs. These estimates omit software development, exploratory inspection, transfers and AI inference, whose total costs we did not meter. The longer clips added 2.49 GB of archive data. The principal benefit there is the smaller set of dates to review.

Apollo scientists [reported effects during eclipses](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_1_Science_Reports_1970_1971.pdf#page=16) decades ago. The [Apollo 17 experiment](https://ntrs.nasa.gov/api/citations/19760026027/downloads/19760026027.pdf) and [modern long-period glitch work](https://doi.org/10.1029/2025JE009277) also discuss them. Here we tested a compact search rule on short-period records. The instruments could respond to cooling hardware, lunar material, electronics or operating procedures. We have three later total eclipses, no independent lunar deployment, and no evidence that this searches arbitrary years without a full-moon shortlist.

## Reproduce

From this directory, the first three checks use only the standard library. The waveform scripts require the [Apollo XA archive](https://doi.org/10.7914/SN/XA_1969) with [restored timing](https://doi.org/10.3847/PSJ/ac87af). Allow about 6 GB of space. The raw files are pinned in three manifests. The [catalog](catalog/README.md), [temperature](catalog/sources.md) and [geometry](geometry/README.md) directories document their other sources and dependencies.

~~~sh
python3.12 -I check.py
python3.12 -I catalog/check.py
python3.12 -I geometry/check.py
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python numpy==2.5.5 scipy==1.18.1 obspy==1.5.2
PY=.venv/bin/python
for part in train test
do
    "$PY" fetch.py "$part" && "$PY" prepare.py "$part" --check || exit 1
done
"$PY" learn.py --check
"$PY" rank.py train --check
"$PY" rank.py test --check
"$PY" verify_reader.py
"$PY" phases.py --check
"$PY" wide_fetch.py
"$PY" wide.py --check
"$PY" verify_wide.py
"$PY" stress.py --check
"$PY" lags.py --check
"$PY" display.py --check
~~~

The original [timing trials](timing.csv) record a particular machine and load. To benchmark again in a separate checkout, use the test rank command with the additional flag `--time`. This replaces the timing CSV.
