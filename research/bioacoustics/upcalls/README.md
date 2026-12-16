# Which right whale calls reach the review queue?

**North Atlantic right whale upcalls · 15 December 2026 · Retrospective comparison**

For the same 2,890 review slots, a two-stage ranking matched **1,387 of 3,228 reference calls**, up from **1,344** with our original ranking. A tree model narrowed the list before the hybrid ranked the remaining clips using a more expensive audio model, Perch. The shorter list would require **84.4% fewer Perch evaluations**. The tree model still had to score every candidate.

[Counts by recording group](groups.csv) · [Single-day timings](brunswick.csv) · [Check the totals](verify.py) · [Other acoustic studies](../README.md)

## What changed at the same review budget?

We replayed saved scores from roughly 289 hours of audio. Each method selected the same number of five-second clips from each recording group. We counted a match when the selected peak fell within 1.5 seconds of an annotated call center in the same recording.

| Ranking | Clips requiring Perch | Distinct matches | Share of references |
| --- | ---: | ---: | ---: |
| Original hybrid | 36,992 | 1,344 | 41.6% |
| Trees alone | 0 | 1,349 | 41.8% |
| Two stages | 5,780 | 1,387 | 43.0% |
| Full combination | 36,992 | 1,393 | 43.2% |

The original and two-stage queues shared 1,193 matches. The two-stage queue gained 194 and lost 151, a net increase of 43. It improved on the original in nine groups, tied in two and lost one match at Brunswick. Removing the largest gain left 30 additional matches.

The full combination found six more matches than the two-stage ranking. Trees alone beat the original by five without using Perch. These comparisons separate the value of combining two rankings from the cost of applying both to every clip.

## How much of the gain carried over?

We developed the two-stage rule after examining the first seven groups. For five additional recorder-days, we fixed the rule before applying the tree model. We had already seen the original hybrid's results on those days. The follow-up required at least as many matches overall as the original and a loss of at most two on any one day.

| Recording groups | References | Review slots | Original hybrid | Trees alone | Two stages | Full combination |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial seven | 2,982 | 1,690 | 1,140 | 1,129 | 1,165 | 1,176 |
| Five additional days | 246 | 1,200 | 204 | 220 | 222 | 217 |

On the five additional days the two-stage ranking gained 18 matches over the original with no daily loss. Trees alone accounted for most of that gain. Several groups share sites or collection protocols. A prospective test would need new deployments and a rule fixed before inspecting any model's results.

Changing the matching tolerance gave the same net gain at all three settings. Each row below reuses the same queues.

| Tolerance | Original hybrid | Two stages | Shared | Gained | Lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1.0 s | 1,308 | 1,351 | 1,163 | 188 | 145 |
| 1.5 s | 1,344 | 1,387 | 1,193 | 194 | 151 |
| 2.0 s | 1,344 | 1,387 | 1,193 | 194 | 151 |

## How we ranked and matched clips

An acoustic search supplied 3,072 candidates per recorder-day, with 240 review slots. The Gulf of St. Lawrence group pooled 3,200 candidates and 250 slots across fifty half-hour recordings. A clip outside the candidate list could never reach a reviewer. The review budget amounts to 4 hours and 50 seconds of playback before accounting for overlap or reviewer effort.

- **Original hybrid.** Combine an audio embedding from Perch with acoustic features from a five-second window.
- **Trees alone.** Score each peak using 256 extremely randomized trees trained on Canadian audio. Inputs describe three seconds around the peak and include the strengths of 103 rising frequency paths, their time reversals and spectrogram summaries.
- **Two stages.** Keep twice as many tree-ranked candidates as review slots. Rank this shortlist separately by the hybrid score. Add each candidate's two ranks within the shortlist and keep the lowest sums.
- **Full combination.** Add the same two ranks across the complete candidate list.

For ties we used recording order, then peak time. Within each recording we processed the selected peaks in time order and paired each with the earliest remaining reference within the inclusive tolerance. Each peak and reference could count once. We used the supplied Canadian call times and definite US annotations. The sources differ in annotation policy. Unmatched clips may contain uncertain or unmarked calls, and missed detections cannot establish whale absence. The northeast offshore day has a 52-second coverage gap.

## How long did it take at Brunswick?

We ran the three methods below on the same local recording from 8 January 2016, with three warm runs each on an Apple M4 Pro CPU. Each run repeated the acoustic search and returned 240 ranked candidates. On this day each faster method matched one fewer reference than the original.

| Ranking | Median time | Range | Matches |
| --- | ---: | ---: | ---: |
| Original hybrid | 83.69 s | 82.40–84.72 s | 86/88 |
| Trees alone | 2.16 s | 2.06–2.41 s | 85/88 |
| Two stages | 14.84 s | 14.75–15.08 s | 85/88 |

The hybrid used three CPU threads and batches of 32. The trees used three workers and batches of 256. The timings exclude training, downloading, model loading and human review. They describe one machine and one day. The full study replay used previously computed scores, so its reduction in Perch evaluations does not measure total runtime or energy savings.

The archive teams supplied the reference annotations. We specified the shortlist and ranking rule. The models scored clips. The experiment does not establish that AI invented the procedure. We did not measure the cost of discovering and tuning it, so we cannot estimate how many uses would recover those costs.

## Check the evidence

Run this command from the repository root with Python 3.12. It uses only the standard library.

~~~sh
python3 -I -B research/bioacoustics/upcalls/verify.py
~~~

Each row of [groups.csv](groups.csv) covers one recording group at one tolerance. The four method columns count matched references. The shared column counts references reached by both the original and two-stage rankings. The checker verifies the budgets, match bounds, paired totals, follow-up criterion and timing summaries against this report.

A separate calculation using the archived candidate scores and reference times reproduced all 36 group and tolerance comparisons. The public tables contain only aggregates. They let readers check the arithmetic but cannot reconstruct individual matches, refit models or reproduce the timing runs. This comparison tests a ranking rule on existing predictions. It leaves the cost of finding the rule and any advantage from automated discovery unmeasured.

## Recording sources

The [Gulf of St. Lawrence archive](https://doi.org/10.20383/101.0241) supplies Canadian recordings and annotations. Its [catalog entry](https://catalogue.cioosatlantic.ca/en/dataset/ca-cioos_d081aca2-ec02-4063-9cd9-29dd3e1f1a05) describes the collection and license. We used resampled audio and report derived counts.

The US recordings come from NOAA's Northeast Fisheries Science Center [DCLDE 2013 archive](https://doi.org/10.25921/zaea-1s39) and [eight additional days](https://doi.org/10.25921/2c09-ng58). The [NOAA annotation guide](https://www.fisheries.noaa.gov/resource/data/noaa-nefsc-north-atlantic-right-whale-acoustic-data-and-annotations) explains the distinction between definite and possible detections.
