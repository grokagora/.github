# An A22-like signal on 27 May 1977

**Candidate, with conflicting evidence.** A horizontal waveform at 18:12:47 UTC matches known A22 records at four Apollo stations. Vertical components separately support the match. The Apollo 17 gravimeter failed to corroborate it despite recovering all five calibration examples. The time is an alignment point. Neither the moonquake origin time nor a new catalog event has been established.

## What was predicted and what happened

| Test | Result at 18:12:47 UTC | Decision |
| --- | --- | --- |
| [S15 and S16 horizontal](comparisons.csv) | Two A22 examples score 0.1691 and 0.1672 across two windows. Best A7 or A74 example 0.0123 | Passed |
| [S12 and S14 horizontal](followup.csv) | Fixed-lag correlations 0.0556 and 0.0576. One of 67,973 paired shifts matched or exceeded their sum | Passed |
| [S17 gravimeter](gravity/tests.csv) | Correlation 0.0833, with 8,760 of 37,607 shifts as high | **Failed** |
| [S12, S15 and S16 vertical](gravity/vertical.csv) | Zero additional lag. Correlations 0.0839, 0.1624 and 0.1702. None of 81,489 paired shifts reached the mean | Passed |

The [plan](protocol.md) used 15 fresh two-station dates chosen from known A7, A22 and A74 entries. After excluding 30 minutes on either side of every expanded catalog start, [219.3 hours](coverage.csv) were eligible. The [screen](picks.csv) retained three peaks from up to 45 possible selections. Only the May A22 peak qualified for the other stations. The October A7 peak failed the source calibration requirement. The April peak fell below the waveform threshold.

| Query family | Fixed starts recovered | Misassignments among the other ten fixed starts | Matches to the 72 negative controls |
| --- | ---: | ---: | ---: |
| A7 | 0/5 | 0 | 0 |
| A22 | 2/5 | 0 | 0 |
| A74 | 4/5 | 0 | 0 |

[All classifications](classifications.csv) count five incomplete fixed starts as misses. Three negatives also lack complete records. All eight [earlier times](../README.md) favored A7 over these two rivals, but the A7 validation failure disqualifies that interpretation from this particular test. Three families are a narrow comparison set.

For the qualifying A22 peak we froze signs and delays from two different events before testing S12 and S14. The plus-one fraction was 0.00002942 against a limit of 0.05/45. The [later vertical challenge](gravity/vertical.md) used five different events and the same target time. Its fraction was 0.00001227. All five leave-one-out controls passed. This challenge followed the gravimeter failure. It tests a different component of the same instruments at the same sites. Shift comparisons use overlapping intervals on individual days. They are descriptive rankings under time shifts and cannot be multiplied into a discovery probability.

## A fifth station disagrees

The [gravimeter survey](https://doi.org/10.1002/2014JE004724) reported 12 detections among 13 known A22 events by inspection. Its 1.4–1.8 Hz band motivated a [separate waveform prediction](gravity/protocol.md). We froze the [alignments](gravity/predictions.csv) on S15 and S16 before reading the target gravimeter tape. Five of eight catalog examples qualified, favoring stronger repeats. The A22 entry on 26 May at 14:03 failed the alignment filter.

All five [leave-one-out tests](gravity/calibration.csv) beat every valid shift. Their gravimeter correlations were 0.582–0.653 within 0.125 seconds of prediction. At 18:12:47 the target was much weaker and the shift fraction was **0.233**. Its band-limited RMS was 1.33 times the tape median, which does not establish a waveform match. Poor sensitivity to weaker repeats remains possible. The failed test weighs against a confident A22 identification.

## Could this be the 18:43 entry?

The [corrected long-period catalog](https://zenodo.org/records/3560482) records an unclassified S12 interval from 18:43 to 19:05 UTC. The proposed anchor clears the 30-minute veto by only **13 seconds**. The previously examined [S12 A1 comparison](../../waveforms/README.md) used that later time. Its waveform window starts after both candidate windows. Searches within two minutes of 18:43 for either polarity found no convincing A22 match on the gravimeter or vertical components. The corresponding shift fractions were 0.152 and 0.889.

[Band-limited S12 vertical RMS](gravity/contrast.csv) from 120 to 600 seconds after 18:43 reached 1.24 times the daily median, versus 0.95 at the earlier time. A distinct S12 disturbance is plausible. This comparison cannot rule out a catalog clock or transcription error, a long coda, or another overlapping source. No [dated short-period interval](https://doi.org/10.5281/zenodo.8373651) overlaps 17:42:47–19:05, including the alternate S15 day-of-year interpretation. That list omits S12. No claim is made about priority over other searches.

## Instrument and archive checks

The [weekly operations report, pages 128–131](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=128) places the gravimeter in high seismic gain. S12 temperature returned on scale on 27 May. The listed network outage on that date was at 14:29–14:33 UTC. An S12 vertical warning on the October 1975 reference does not affect the vertical test, which used separate records.

[Raw counts](gravity/repeats.csv) from [JAXA work tapes](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data) showed no exact duplicate among 295 blocks of 32 frames across five stations. We compared the first 1,140 seconds to the rest of the same tape and tape 16.19, which covers the preceding day's A22. In the retained data, the maximum time step was 0.605 seconds. This test misses altered samples and copies outside those tapes.

[Published glitches](https://doi.org/10.5281/zenodo.15715187) affect all four passive stations. As a sensitivity check, we removed every flagged candidate interval on each station, including any component, plus 20 seconds on either side for filter spread. The [nine comparisons](gravity/masked.csv) retained 282–354 of 480 seconds each. All remained positive. The strongest S16 early horizontal correlation rose from 0.313 to 0.471. This diagnostic reuses the selected times and does not provide another significance test. S12 and S14 calibration commands occurred shortly after 19:06 UTC, after the listed interval.

## Reproduction

Run `python3.12 -I check.py` here for offline table and registration checks. The protocol, screen decisions, gravimeter plan, alignments and vertical plan were locked in commits `534d7b3`, `eba7ed2`, `76240c3`, `c98ed09` and `713a22f`, respectively.

For full replay, start in this directory. The first three commands populate shared archives. The MiniSEED files use the [Apollo network](https://doi.org/10.7914/SN/XA_1969) and [restored timing trace](https://doi.org/10.3847/PSJ/ac87af). The gravimeter reader decodes [normal-bit-rate tracking frames](https://darts.isas.jaxa.jp/missions/apollo/format/Work_N_Format.html) using one-based day counts, the 31 measured even words from 4 through 64 and interpolation across the missing slot. It keeps first occurrences in monotonic tracking time. SHA-256 manifests pin downloaded data. JAXA tape identifiers and MD5 sums come from the [file inventory](https://darts.isas.jaxa.jp/missions/apollo/Exabyte_filelist_ver.2.xls). The mission report was reviewed manually.

```sh
python3.12 -I ../fetch.py
python3.12 ../transfer/neighbors/fetch_days.py
python3.12 -I ../prior/run.py --fetch
python3.12 fetch_records.py
python3.12 fetch_records.py --followup
uv run --python 3.12 classify.py --check
uv run --python 3.12 followup.py --check
python3.12 -I tables.py
cd gravity
python3.12 sources.py
python3.12 fetch_vertical.py
uv run --python 3.12 align.py --check
uv run --python 3.12 gravity.py --check
uv run --python 3.12 vertical.py --check
uv run --python 3.12 audit.py --check
uv run --python 3.12 masked.py --check
```
