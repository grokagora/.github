# Three A74 candidates recorded at five Apollo sites

**[A third A74 candidate](short/README.md)** on 28 April 1977 passed checks at five Apollo sites. A [rise-time prediction](physical/README.md) failed. [Listen to April and March](https://grokagora.com/research/apollo/).

In a separate [869-day search](gap/README.md), two signals over 30 minutes from any expanded catalog start passed all three short-period tests and both long-period checks. The stronger one, 7 September 1974, matched a known A6 pattern at four sites.

**[Two dates in one row](calendar/README.md)** appeared 7,995 times in the Apollo 15 short-period catalog. Our proposed label order agreed better with spectral evidence on 20 of 24 test days. [Inspect the recordings and compare both assignments](https://grokagora.com/research/apollo/calendar/).

## Original search on long-period channels

**11 March 1976 and 28 May 1977.** At both times the Apollo 17 gravimeter recorded a waveform predicted from the Apollo 15 and 16 seismometers. Independent checks on Apollo 12 and 14 and on three vertical channels also passed. All six usable A74 references outside the templates matched both waveforms more closely than any of 160 usable records from 62 other groups.

Neither time has a start within 30 minutes in the [expanded long-period catalog](https://pds-geosciences.wustl.edu/missions/apollo/seismic_event_catalog.htm). **Published short-period thermal-event windows overlap both signals.** The evidence supports previously unassigned A74-like waveforms. It leaves open overlapping events, earlier detections and catalog errors. A74 is a known source group. These times mark waveform alignments. The origin times remain unknown.

![Five aligned channels show the first 16 seconds and correlations over eight minutes.](waveforms.png)

[Samples for inspection](waveforms.json) show 120–600 s on the vertical channels of S12, S15 and S16, the first horizontal of S14 and the gravimeter of S17. The last channel uses the measured +0.1875 s offset. Each displayed series is centered and scaled to unit RMS. The display uses the clipped, filtered series from the analysis. The main gravimeter test uses the full first 600 seconds.

## Predictions and observations

The [earlier A22 candidate](../families/README.md) missed its independent gravimeter test. For this search we calibrated four separate waveform families, fixed the dates and tests, then kept the Apollo 17 samples out of the search and follow-up rankings. The final gravimeter test had a fixed shift-fraction threshold of 0.05/32, or 0.0015625.

| UTC alignment | 11 Mar 1976, 23:23:08.875 | 28 May 1977, 06:06:14.250 |
| --- | ---: | ---: |
| S15 and S16 screening score | 41.55 | 21.25 |
| S12 and S14 horizontal correlations | 0.136, 0.347 | 0.047, 0.137 |
| Paired shifts as high | 0 / 78,110 | 0 / 65,631 |
| S12, S15 and S16 vertical correlations | 0.214, 0.198, 0.305 | 0.089, 0.120, 0.168 |
| Paired shifts as high | 0 / 78,538 | 0 / 69,908 |
| S17 signed correlation, lag | 0.283, +0.1875 s | 0.218, +0.1250 s |
| S17 shifts as high | 0 / 30,669 | 2 / 34,173 |
| S17 plus-one fraction | 0.00003261 | 0.00008779 |
| Six non-training A74 correlations | 0.222–0.392 | 0.136–0.214 |
| Best other group | A7, 0.144 | A1, 0.065 |

[Screening](selected.csv) · [Horizontal](horizontal.csv) · [Vertical](vertical.csv) · [Gravimeter](lsg.csv) · [All source comparisons](rivals.csv)

The [110 dates](dates.txt) contained 2,245.8 hours of usable two-station exposure. Vetoing 30 minutes on either side of all catalog starts left **1,655.2 hours**. Of 18 [selected unlisted peaks](selected.csv), 11 passed both passive-station checks and two passed Apollo 17. A third A74 on 24 June 1977 missed at 69/38,638 after adding one to both counts. It remains a failure. The 12 March 1976 A22 peak had fewer than 10,000 valid gravimeter shifts and failed too.

**Recovery is incomplete.** The screen identified 6/11 known A6 starts, 4/7 A7 and 2/2 A22. The scan had no known A74 starts. Of the six strongest correctly identified controls selected for follow-up, five passed both passive checks, three passed S17 and only two passed everything. These six were selected for strength. They cannot estimate survey completeness. Training recovery was 13/14 [leave-one-out tests](calibration.csv), including 3/3 for A74.

## Can the two candidates identify other A74 recordings?

**Yes, in all four tests.** We reserved every other cataloged A74 event in the two [JAXA gravimeter intervals](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data). We had already used some of their passive-station data. The four gravimeter traces had not been used. After seeing the two candidates, we [fixed the challenge](prediction.md) and [predicted times and polarities](forecasts.csv) from S15 and S16 before loading those gravimeter records.

Only the March and May candidate gravimeter segments entered the new S17 template. At the common alignment for each test, both contributed positively. The rule required two of four matches with shift fractions at most 0.05/4.

| Known A74 start in 1976 UTC | Two-candidate correlation | Shifts at least as high | Original three-record correlation |
| --- | ---: | ---: | ---: |
| 17 March 01:23 | 0.204 | 0 / 21,627 | 0.334 |
| 9 April 14:25 | 0.277 | 0 / 46,806 | 0.494 |
| 13 April 12:02 | 0.213 | 5 / 49,260 | 0.284 |
| 8 May 04:33 | 0.303 | 0 / 50,071 | 0.626 |

The [results](challenge.csv) support a shared waveform. The original template performed better on all four. This is a timing-conditioned test on known events. It does not show that the candidate template alone could locate those events in an unrestricted survey. S14 was unavailable for the final three examples.

## Two overlaps with known long-period starts

* **7 June 1976 at 01:08:35.500 UTC.** An A7 waveform coincides with the unclassified 01:10 start. S17 correlation was 0.346, greater than all 37,979 controls. Six of seven usable A7 records beat all 159 rivals. This is a proposed association with an existing entry.
* **27 April 1977 at 20:42:24.500 UTC.** The 20:43 row carries an A17 label. S17 correlation to the A7 template was 0.313, greater than all 37,300 controls. The original comparison lacked an A17 reference. A [separate comparison](a17.csv) found the three other 1977 A17 records mutually similar at 0.345–0.374, but only 0.038–0.042 against this signal. Six separate A7 records scored 0.138–0.272. A 20:37 impact flagged near station 14 may overlap the signal. We cannot exclude an A17 event under the A7 waveform.

The [780 catalog comparisons](catalog.csv) include two more crossings near other or unknown labels. The two higher-scoring overlaps took the two A7 secondary slots. None of these overlaps count toward the two unlisted A74 candidates.

## Counterevidence and prior work

* **Other detections.** The [corrected long-period list](https://zenodo.org/records/3560482) has the same 13,057 distinct starts as the expanded list. March is bracketed by 21:50–22:10 and a 00:40 entry the next day. May is bracketed by the prior day's 23:28 entry and the 09:48 impact. The [2005 A1 search](https://doi.org/10.1029/2005JE002414) and [2007 survey](https://doi.org/10.1029/2006JE002847) list other events on 28 May at 12:23 and 10:39 respectively. The [gravimeter survey](https://doi.org/10.1002/2014JE004724) examined selected known nests. Its high A22 recovery motivated a previous test. None of these comparisons establishes priority over unexamined catalogs.
* **Thermal events.** [Short-period list](https://doi.org/10.5281/zenodo.8373651) entry S14 8024 spans 23:29–23:51 UTC in March. S15 9453 spans 05:57–06:18 in May by calendar date. The alternate day-of-year reading gives S15 9467 at 06:22–07:07. The [classification study, section 4](https://doi.org/10.1029/2023JE008153) attributes Type 1 to lunar module thermal activity and can classify by the strongest event in a window. The [cross-check](overlaps.csv) cannot match undated rows or cover S12. Removing S14 from March's horizontal validation left S12 above all 78,110 shifts. Removing S15 from May's vertical validation left S12/S16 above all 70,451 shifts. The [correlations](without_sp.csv) at the overlapping sites are positive where measurable after removing short-period windows, glitches and rail hits. Only 68.6 seconds in March and 101.4 in May remained in the affected windows. These [sensitivity checks](stations.csv) reuse the selected times.
* **Glitches and clipping.** Raw March horizontals at S12, S15 and S16 hit the digital limits. Neither the three verticals nor S14 or S17 did. Removing all [listed station glitches](https://doi.org/10.5281/zenodo.15715187) and each component's rail hits with 20 seconds of padding on both sides retained 227–480 seconds per interval in March and 104–375 seconds in May. All 19 March and 18 of 19 May [individual correlations](components.csv) stayed positive. The late S12 second horizontal in May was negative. No calibration command coincided with either signal.
* **Recording and clocks.** [Raw count checks](telemetry.csv) compared 534 blocks of 32 frames at the two times to other sections of their tapes and the training tapes. None recurred exactly. All 466 uniquely matched blocks of 128 MH1 samples had first-sample offsets of 0.065–0.076 s from their corresponding frame tags. Six of 472 blocks lacked an exact unique match. No retained frames bore synthesized-time flags. This cannot exclude modified copies or systematic shared timing errors.
* **Operations.** The [18 March report, pp. 94–99](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1976.pdf#page=94) documents S17 seismic high gain and a later S14 signal loss on 17 March. The [1 June 1977 report, pp. 128–131](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=128) records a 32-minute change to S17's 61-hour timer. The analysis uses tracking timestamps. The reported network interruptions on 28 May fall outside 06:06–06:26 UTC. Mission reports were checked manually.

## Method and limitations

The user set the scientific goal. The automated analysis chose dates, templates and thresholds, implemented the search and examined counterexamples. It combines established [multi-component correlation](https://doi.org/10.1029/2020JE006424) with a prediction on a different instrument. No comparison of efficiency with human analysts was made.

Each PSE template sums signed, normalized training segments. The horizontal screen uses the first and later 480-second intervals on S15 and S16. Its score is the sum of four signed daily robust scores divided by two. S12/S14 and the three verticals have to reproduce the same polarity at exactly that time. The S17 statistic correlates 1.4–1.8 Hz signals with a single ±0.25 s allowance at every trial. The controls shift all relevant channels together by whole seconds outside ±1,200 seconds, retaining the fractional timing. We report (1 + shifts as high)/(1 + valid shifts).

The fractions are ranks in overlapping, autocorrelated windows on the same day or work tape. Shared telemetry, noise and the choice of near-event dates limit interpretation. These ranks cannot be multiplied into a probability of discovery. The 32-slot bound covers the registered candidate pools. Other studies and exploratory diagnostics are separate. The [190-record comparison](rivals.csv) uses the two screening stations again and contains 166 usable examples, unequally distributed across source groups. This checks source specificity without establishing a unique epicenter.

## Reproduction

Run `python3.12 -I check.py` from this directory for offline decisions, source ranks, calibration, registration hashes and the waveform export. It does not recompute the raw traces.

| Locked before the next stage | Commit |
| --- | --- |
| [Calibration](training.md) | `3f4fcdf` |
| [Search protocol](protocol.md) and [training offsets](offsets.csv) | `40534b4` |
| [Candidate times and signs](selected.csv) | `fd6f9ab` |
| [Raw counts and rival comparison](audit.md) | `90023e0` |
| [Gravimeter targets](tapes.csv) | `5f6771c` |
| [Additional overlap checks](alternatives.md) | `85a33ad` |
| [Transfer rule](prediction.md) and [four fixed predictions](forecasts.csv) | `620b82c`, `1d969d3` |

For waveform replay, first populate the [family study caches](../families/README.md#reproduction), including its gravimeter and vertical files. The [Apollo network](https://doi.org/10.7914/SN/XA_1969) supplies the MiniSEED files with [restored timing](https://doi.org/10.3847/PSJ/ac87af). [JAXA](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data) provides [work tapes](https://darts.isas.jaxa.jp/missions/apollo/format/Work_N_Format.html) and the [tape index](https://darts.isas.jaxa.jp/missions/apollo/Exabyte_filelist_ver.2.xls). SHA-256 manifests pin downloaded files. The training stage uses 275 MB, the screen 493 MB, the first follow-up 96 MB and S17 about 611 MB before accounting for shared files. The four-event transfer check adds roughly 140 MB. On the development run, the paired screen took about 144 seconds from local files, with 108 CPU seconds in user mode. Archive transfer times vary.

```sh
python3.12 acquire_data.py
uv run --python 3.12 train.py --check
python3.12 fetch_pse.py screen
uv run --python 3.12 screen.py --check
python3.12 fetch_pse.py followup
uv run --python 3.12 followup.py --check
uv run --python 3.12 tapes.py --check
python3.12 fetch_lsg.py
uv run --python 3.12 lsg.py --check
uv run --python 3.12 rivals.py --check
uv run --python 3.12 telemetry.py --check
uv run --python 3.12 diagnostics.py --check
uv run --python 3.12 alternatives.py --check
uv run --python 3.12 export.py --check
uv run --python 3.12 figure.py
uv run --python 3.12 predict.py forecast --check
uv run --python 3.12 predict.py challenge --check
```
