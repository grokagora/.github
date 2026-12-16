# When the search falls silent

**Grokagora · First Signal · 16 December 2026**

In the [three-ocean search](../transfer/README.md), two halves of a timing pattern agreed on the right recording and offset 83 times in 261 attempts. On eight more dates in the Azores, the same rule answered **once in 120 attempts**. The other 119 times it declined. Removing the correct recording produced no false matches, but a rule that almost never answers tells us little about the risk of a wrong answer.

We tested whether the timing of marked calls could recover the recording they came from and undo an artificial shift. Each query kept one mark per occupied time bin. We shifted the pattern by a nonzero number of bins, wrapping at the ends. Each half searched all candidate recordings at every circular offset. Both halves had to pick the same unique winner. An exact answer required both the right recording and the exact correction. Neither an archive timestamp nor the identity of an animal can be established by this test.

## Six receivers at São Jorge

We searched 1,152 hours across six pressure recorders. Only one supplied labels. Of its 192 hours, 120 had eligible patterns and 116 of those occupied at least 20 bins. We kept the other hours as possible answers. The dates were unused for grading, although the annotation tables and the source team's selection criteria were already familiar. The five additional instruments supplied alternatives to the labeled recorder.

| Comparison | Queries | Exact | Wrong recording | Right recording, wrong offset | Declined |
| --- | ---: | ---: | ---: | ---: | ---: |
| São Jorge, original | 120 | 1 | 0 | 0 | 119 |
| São Jorge, all unmarked | 120 | 7 | 0 | 1 | 112 |
| São Jorge, adjacent | 120 | 10 | 4 | 1 | 105 |

The original score compared energy ranks at marked positions with unmarked positions at least two bins away from a mark. Broadband energy with the same rule yielded no answers. After reviewing the original result, we tried using all unmarked bins as the reference and then comparing each mark with its two immediate neighbors. The latter gained nine exact answers and introduced five errors. **All five errors survived agreement across three random splits.** Those splits reused the same marks and recordings.

Four errors picked the same neighboring recorder in the correct hour, even with the true recorder available. Removing the true recording left four accepted errors. Removing all six recordings from that hour left none. We counted each substitution as a wrong answer.

### A second measurement

The pressure results predicted that the neighboring receiver would lead by 15–20 seconds in four selected hours on two dates. Before retrieving the vertical motion channels, we fixed the lag search and comparison with seven other dates at the same clock hour. We ranked power in 100 ms intervals and checked 801 lags from −40 to +40 seconds. A match had to beat all seven alternatives and fall within five seconds of the prediction.

All four 15–27 Hz motion peaks passed, with leads of **14.6–19.3 seconds** and a maximum discrepancy of 1.8 seconds. Broadband motion passed in none. On the other six dates, only five of 144 hours beat the alternatives with a lead of 10–25 seconds. **Twenty-one** did so with a lag of that size. The selected hours shared deployments and recording conditions. The result supports common timing in those hours, while the direction and cause remain uncertain. [Motion comparisons](motion.csv)

## Antarctic sonobuoys

The ENRICH voyage supplied much shorter patterns. Using the original database times, the split search declined all 28 queries with strict file checks and all 67 in an expanded analysis. Both the original reference and the all-unmarked comparison failed. The expanded analysis admitted files with a four-byte discrepancy in the outer WAV length after checking the internal data lengths. This amendment was recorded before grading. The two samples overlap.

We also asked an easier question. If we supply the correct five-minute block **and** offset, can the pattern identify the receiver among the two or three active at that time? The first two rows cover the later portion of the initial test. The strict check left one of four dates. The expanded analysis retained all four.

| Receiver choice with time supplied | Queries | 15–27 Hz correct | Broadband correct |
| --- | ---: | ---: | ---: |
| Initial, strict headers | 11 | 6 | 5 |
| Initial, expanded | 50 | 36 | 25 |
| Six more dates | 34 | 15 | 16 |
| Same follow-up, strict headers | 22 | 10 | 11 |

The apparent advantage did not carry to six additional dates on the same voyage. We specified this follow-up before measuring those recordings. Of the 34 queries, both scores won six, the narrow band alone won nine and broadband alone won ten. Neither won the remaining nine. A tie earned no credit. [Paired receiver choices](assisted.csv)

The timing patterns also limited the harder search. Twenty-one occupied just one bin, eleven occupied two and one occupied three. For these 33 queries, at least one half has zero or one mark. With the marked-rank sum, an empty half ties and a single mark can reach the same top rank in every recording in this sample. Only one query could pass this split rule. All 34 declined. The known-time test avoids this particular ambiguity.

## Bird surveys in Spain and the Arctic

We fixed the rules before grading the held-out dates. We searched all recordings from the start, including earlier recordings and recordings without marks. We held out **queries**. A recording had to contain at least one eligible bird mark to supply a query.

| Held-out sample | Queries | Exact | Wrong recording | Right recording, wrong offset | Declined |
| --- | ---: | ---: | ---: | ---: | ---: |
| Spain | 43 | 0 | 0 | 0 | 43 |
| Arctic | 80 | 2 | 0 | 0 | 78 |
| New Arctic plots | 45 | 1 | 0 | 0 | 44 |

Spain contributed 43 patterns from 146 held-out recordings. None occupied 20 bins. The Arctic contributed 80 from 96 sessions, including 49 patterns with at least 20 bins. The four new plots form a subset of the Arctic row. Neither survey reached the target of 50% exact recovery. These tests use bird-specific frequency and time scales.

We compared the lossless reference with a controlled MP3 encode and a copy aligned by removing the delay measured on a synthetic impulse. The Arctic split recovered one pattern before correction and two after it. In Spain both versions declined every query. Neither produced a one-bin delay error on the held-out dates, so the correction could not demonstrate the required reduction in those errors. This test used one encoder and decoder combination.

The survey teams supplied the recordings and annotations. We chose the search rules, frequency ranges and tests for accepting a match. Independent implementations checked the decisions. The comparisons measure coverage and mistakes at matched search sizes. They do not measure total computation or establish that AI devised a more efficient search.

## How to read the evidence

- [Coverage](coverage.csv) separates all candidate recordings from the windows eligible to supply queries. Its density columns count windows by number of occupied bins. The search size is the number of candidates times the offsets per candidate, before removals. All scores within a sample used the same recordings, shifts and query splits.
- [Search outcomes](outcomes.csv) give the full pattern and the split rule, plus three-split unanimity for São Jorge. A tied maximum declines. The last two columns count acceptances in separate searches after removing the source alone or its entire nominal time group. Every such acceptance is wrong. The Arctic groups also require the same area.
- [Matched comparisons](paired.csv) partition the same queries into cases where both methods were exact, only one was exact or neither was exact. The two MP3 versions are paired directly. The other comparisons use the designated score for that sample. Do not sum across methods or overlapping samples.
- [Motion controls](motion.csv) split the 192 hours into the four selected hours, the remaining 44 on those dates and the 144 on six other dates. Leads and lags count peaks 10–25 seconds away in either direction that beat every alternative date. The last four fields apply only to the selected hours. Negative lag means the neighboring station leads.

For marine recordings we skipped the first minute and ranked energy in five-second bins within each recording. São Jorge had 708 possible offsets and ENRICH had 48. The narrow band was 15–27 Hz. The score names are `distant` for the original reference, `all` for the marked-rank sum and `local` for the adjacent comparison. The `broadband` control used unfiltered power with the original reference at São Jorge and the sum at ENRICH.

For birds we used 470 one-minute Spanish recordings and 228 Arctic sessions trimmed to a common 290 seconds. We took interval midpoints and searched all half-second offsets. The `cells` score counts 1–8 kHz spectral cells exceeding ten times the recording median at that frequency in 100 ms frames. Controls use peak or total normalized power, band power, broadband power or marks rotated within ten-second blocks. The `mp3` and `aligned` scores use the same cell count after encoding at 48 kbit/s with a nonseekable stream. The measured delay was 1,105 samples at 22,050 Hz.

## Check the tables

Run [verify.py](verify.py) offline with Python 3.11 or later from this directory.

```sh
python3 -I verify.py
```

The checker reconciles denominators, paired wins, withdrawal counts, motion controls and the report tables. It uses only these aggregates and the Python standard library. The release excludes individual recordings and annotations. The checks cannot reconstruct the audio rankings or provide an independent field replication.

## Data and acknowledgments

- [São Jorge OBS Network](https://doi.org/10.7914/d5w4-v395), network 4U, via EarthScope. We used the [WhaleSeg study](https://arxiv.org/abs/2609.13281) and its [manual annotation table](https://anonymous.4open.science/api/repo/WhaleSeg-2B13/file/data/processed_annotations/all_annotations_all_SNR.csv).
- [2019 ENRICH Voyage sonobuoy recordings and detections](https://data.aad.gov.au/metadata/records/AAS_4600_ENRICH_Sonobuoy_Data), Australian Antarctic Data Centre, version 1, [DOI 10.26179/w901-b438](https://doi.org/10.26179/w901-b438), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We acknowledge the use of the [CSIRO Marine National Facility](https://ror.org/01mae9353) in undertaking this research. See the [sonobuoy methods](https://doi.org/10.3389/fmars.2021.792651). We regrouped detections into occupied time bins and computed new comparisons.
- [BIRDeep study](https://doi.org/10.1016/j.ecoinf.2025.103254) and [original audio and annotations](https://huggingface.co/datasets/GrunCrow/BIRDeep_AudioAnnotations/tree/4168dcc5e6c3ac421c24dc83cf72191e8d26f935). We excluded augmented recordings and one short file.
- [ArcticBirdSounds study](https://doi.org/10.1002/ecy.4047) and [OSF deposit](https://osf.io/b9trx/). We grouped ten segments per session and retained identified bird categories, including named groups. We excluded wing sounds and unidentified calls.
