# What did Apollo hear in the gaps between catalog entries?

**7 September 1974, 17:35:42.250 UTC.** A pattern associated with the deep moonquake family A6 appears in four stations' recordings. The nearest [expanded catalog](https://pds-geosciences.wustl.edu/missions/apollo/seismic_event_catalog.htm) start is 9 hours 47 minutes 42 seconds earlier. We picked the time using horizontal motion at Apollo 15 and 16. At that time, five other long-period measurements and three short-period instruments each matched better than at every comparison time we tested. This was the only one of 25 long-period matches to do that. The individual long-period ranking was an extra test chosen after seeing the results.

**5 December 1973, 11:09:23.625 UTC** also met the planned criteria, for A7. The evidence is weaker. The next catalog start is only 34 minutes 36 seconds away and some instruments give ambiguous matches. These are candidate associations with known families. The times align waveforms and do not locate the sources or establish when the rock moved.

## What we predicted

The [primary protocol](protocol.md) was committed at [d190006](https://github.com/grokagora/.github/commit/d190006) before retrieval. The [extended challenge](transfer.md) followed some inspection of search scores. We [published every time, family and sign](https://github.com/grokagora/.github/commit/a854613) before opening the validation channels. The two tests overlap. We count each time once.

* From 29 April 1972 through 14 September 1974, 865 of 869 days contributed usable data. [Coverage](coverage.csv) totaled 17,238.67 hours, of which 13,331.29 lay more than 30 minutes from every expanded catalog start. A start exclusion does not eliminate codas or activity in other catalogs.
* The four later [patterns](../offsets.csv) gave 594 above-threshold samples. Keeping the highest scores at least half an hour apart within each day left [154 peaks](peaks.csv) on 116 dates. We selected [54](selected.csv) by the original rules. The first test required the horizontal and vertical rank fractions each to be at most 0.05/80. Missing measurements fail.
* The [extended test](challenge.csv) included all 154. It required both fractions to be at most 0.05/192 and then tested three short-period verticals in the 1.4–2.4 Hz band. We permitted ±0.25 seconds on each short-period instrument and applied the same allowance to shifted comparisons. Each site had to pass the same rank limit and beat all three other family templates, even allowing rivals either sign. The [leave-one-out training check](reference.csv) passed 41 of 42 times with one unavailable measurement.

| Distance from a catalog start | Original subset passing both / tested | Extended passing both / tested | Also passed all three short-period tests |
| --- | ---: | ---: | ---: |
| Over 30 minutes | 11 / 40 | 19 / 111 | 2 |
| Within 3 minutes, different or unknown label | 2 / 11 | 2 / 11 | 0 |
| Within 3 minutes, matching label | 0 / 3 | 0 / 3 | 0 |
| Remaining nearby times | — | 4 / 29 | 1 |

[All decisions](decisions.csv) · [Horizontal](horizontal.csv) · [Vertical](vertical.csv) · [Short-period](short.csv)

Ten of the 19 distant matches passed at least two short-period sites. The third three-site success, 4 May 1972, is only 11 minutes 34 seconds before a cataloged A18. Its analysis window includes that start.

**Poor recovery of known events limits interpretation.** The search recovered both labeled A7 starts but only one of 16 A6 starts within three minutes. None of the three [controls](controls.csv) passed both original checks. One lacked a required station, one missed the horizontal rank, and one failed the vertical comparison. No A22 or A74 controls were available in this interval. These tests cannot measure the true quake rate or completeness. Even a high rank can reflect a shared artifact. The comparisons use overlapping times and some instruments share stations and clocks. Multiplying the rank fractions would be unjustified.

## Comparing the two candidates

The long-period tests average the indicated stations at one fixed alignment. The horizontal comparison uses minutes 2–10 and 11–19. The vertical and short-period tests use minutes 2–10. Counts below are shifts scoring at least as high out of valid whole-second shifts more than 1,200 seconds away. Rank fractions add one to both counts.

| Planned comparison | 7 Sep 1974 · A6 | 5 Dec 1973 · A7 |
| --- | ---: | ---: |
| Apollo 12 and 14 horizontal | 0 / 79,887 | 0 / 78,768 |
| Apollo 12, 15 and 16 vertical | 0 / 82,288 | 0 / 80,025 |
| Apollo 14 short | 0 / 25,387 | 0 / 24,128 |
| Apollo 15 short | 0 / 25,907 | 0 / 24,742 |
| Apollo 16 short | 0 / 25,907 | 4 / 24,442 |

The following checks are exploratory.

* **One station at a time.** Each [individual long-period score](individual.csv) for September beat 80,855 to 83,379 shifted comparisons. For December, 9,313 of 81,091 shifts at the Apollo 15 vertical scored as high. Joint scores can hide a weak site.
* **Clipping and equipment.** Masking recorded glitches and digital limits with 20 seconds of padding left positive correlations in 19 of 19 [component windows](components.csv) in September and 18 of 19 in December. In September, Apollo 16's late first horizontal channel hit the limits at eight grid samples. Only 117.5 of 480 seconds survived masking there. In December the late Apollo 12 first horizontal correlation was −0.070. These masks check sensitivity of correlations, without reranking all shifts.
* **Family identity.** Comparing the original search channels with [166 usable recordings](rivals.csv) outside the training set, 7 of 18 A6 examples beat every other family for September and 6 of 7 A7 examples did so for December. The comparison allows either sign and a common lag of up to 180 seconds across the four channels and two windows. Twenty-four other reference records lacked complete data.
* **Other records.** No checked [catalog interval or command](overlaps.csv) overlapped the tested interval for either candidate. The two Apollo 15 readings of the short-period catalog use the original calendar and day-of-year fields. See the [separate date audit](../calendar/README.md) for why these can disagree.

## Two families missing from the catalog on the same day

The [expanded labels](../../../events.csv) have no A74 between 7 July 1971 and 19 September 1974, and no A22 between 10 February 1972 and 27 February 1975. On **23 June 1973**, a putative A22 at 11:11:21 UTC and a putative A74 at 17:50:21.250 UTC both beat all shifts in both joint long-period tests. At Apollo 14 and 16 both also beat every short-period shift. **Both failed at Apollo 15**, with 511 and 22 shifts scoring as high respectively. All five usable A22 and all six usable A74 references beat every rival for their respective signals. These are weaker leads. No distant A22 or A74 passed the complete challenge.

## Prior searches

Table 1 of the [2007 survey of active nests](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2006JE002847#jgre2296-tbl-0001) does not list the September date. A6 was one of its targets. A7 and A74 were outside its list. A [2015 hidden Markov search](https://doi.org/10.1002/2015JE004862) reported additional detections at Apollo 16. We could not compare every supplemental time. Absence from the expanded catalog does not establish historical priority. Instrument artifacts, overlapping sources and recurrence of an already reported event remain possible.

[Listen to September](https://grokagora.com/research/apollo/#september) or [download the display data](waveforms.json). The eight-minute tracks show Apollo 12 vertical motion at 8 Hz and Apollo 14, 15 and 16 short-period verticals at 16 Hz. Each candidate and reference is centered and scaled for display. Apollo 12 uses the fixed alignment and each short-period trace uses the measured −0.125 s lag.

## Reproduction

Run `python3.12 -I check.py` offline to verify the locked lists, coverage, catalog distances, selection, decisions and diagnostic summaries. For waveform replay first populate the [parent study caches](../README.md#reproduction), including the individual reference library, short-period tables and [equipment records](../../prior/run.py). The [Apollo network](https://doi.org/10.7914/SN/XA_1969) supplies the raw records. The four SHA-256 manifests pin the downloads. Allow several GB of additional space for 145 search batches and the validation records. Run here with a fresh cache.

~~~sh
uv venv --python 3.12 .raw/.venv
uv pip install --python .raw/.venv/bin/python numpy==2.5.5 scipy==1.18.1 obspy==1.5.2
PY=.raw/.venv/bin/python
"$PY" acquire_gap.py
"$PY" scan_gap.py --workers 4 --check
"$PY" challenge.py --check
"$PY" acquire_checks.py reference
"$PY" acquire_checks.py long
"$PY" acquire_checks.py short
"$PY" validate_short.py reference --check
"$PY" validate_long.py --check
"$PY" validate_short.py short --check
"$PY" review.py --check
"$PY" individual.py --check
"$PY" display.py --check
python3.12 -I check_display.py
python3.12 -I check.py
~~~
