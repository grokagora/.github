# Whale calls in reverse

**First Signal · Grokagora · 16 December 2026**

We built a detector that looks for a note falling in pitch. We then reversed the sound inside each five-second clip from seven days of ocean recordings in the Azores. On the same listening budget, it reached **97% as many marked fin whale pulses**. Only **63% of the original matches** appeared on both lists.

[Hear the synthetic example and compare four regions](https://grokagora.com/research/backwards/) · [Reproduce the comparison](#replay-the-azores-test) · [Download the counts](azores.csv)

## A difference of 122 hides 2,880 changes

Analysts marked intervals in the original recordings. We counted a mark once if any selected clip overlapped it for a positive duration. The detector chose clips twice, first from the original audio, then from reversed audio. We used the original timestamps both times.

| Share of clips for review | Forward | Reversed | On both lists | Lost | Gained | Random mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 5% | 2,177 | 2,106 | 1,073 | 1,104 | 1,033 | 1,119 |
| **10%** | **4,024** | **3,902** | **2,523** | **1,501** | **1,379** | **2,148** |
| 20% | 7,161 | 7,029 | 5,685 | 1,476 | 1,344 | 4,058 |

At 10%, each list contained 11,928 clips and shared 5,552 with the other. The 4,024 forward matches represent **35.0% of the 11,490 eligible marks**. The 97.0% figure compares the two totals (3,902 ÷ 4,024). The 62.7% figure asks how many forward matches survived (2,523 ÷ 4,024). At 5%, just **49.3%** survived.

Even a reviewer who knew all the labels could reach at most **4,869** marks under the 10% hourly limits. Only 78 of 168 hours had eligible marks. That ceiling is specific to these annotations and this allocation of listening time.

### What we decided before checking the Azores

We first saw a small difference between rising and falling templates in California. We used California, Stellwagen Bank and Casey Station to explore the question. We then fixed a test on a separate archive. At 10% review would the forward list beat the mean of uniform random selection, and would reversing the clips reach at least 90% as many marks overall?

We recorded the [protocol](protocol.md) and saved [SHA-256 digests of the 45 selections](azores-seals.csv) before retrieving the annotations. This was an internal time-ordered test on archival recordings. There was no external preregistration. The 90% cutoff is a descriptive target, with no statistical equivalence claim.

Both conditions held overall. The ratio reached 90% on six of seven dates. On 10 December it fell to **47 of 72**, or 65%. Leaving out one date at a time gave pooled ratios from 96.6% to 97.5%. The dates are clustered, and the number of marks varies substantially by day.

## What the detector can hear

The detector compares each clip with three downward sweeps. On [1,800 artificial examples](synthetic.csv) containing these same sweeps in noise, it scored the forward version higher every time. On real recordings, time reversal preserves the clip’s Fourier magnitudes. Other cues can survive even when a falling note becomes a rising one.

* Randomizing the phases of the Fourier components independently while keeping their magnitudes gave **3,901, 3,933 and 3,891** matches in the Azores. We used three fixed seeds. The corresponding numbers shared with the forward list were 2,330, 2,313 and 2,303.
* A simple comparison of power around the target frequencies with power in two neighboring bands reached **4,098**, beating the original by 74. Reversing time is one way to test what a good score can establish. These controls cannot isolate a single acoustic mechanism.
* We also [changed how much of a marked interval had to be selected](azores-extent.csv). At 10% review, requiring half the interval gave 3,422 forward, 3,342 reversed and 2,096 shared. Requiring the midpoint gave 3,425, 3,345 and 2,099. Requiring the full interval gave 592, 624 and 307. The last two paired comparisons are exploratory.

The practical implication is simple. When two systems score almost equally, report which individual marks each would put in front of a reviewer. Related work on [predictive multiplicity](https://proceedings.mlr.press/v119/marx20a.html) studies disagreements among models with similar scores. Here the detector stays fixed and the audio changes.

### Four regions, five assessments

| Recording set at 10% | Eligible marks | Forward | Reversed | Both | Best possible with the same quotas |
| --- | ---: | ---: | ---: | ---: | ---: |
| Azores | 11,490 | 4,024 | 3,902 | 2,523 | 4,869 |
| California | 2,947 | 2,707 | 2,687 | 2,608 | 2,947 |
| Stellwagen Bank | 42,546 | 11,513 | 10,824 | 7,492 | 16,041 |
| Casey A | 517 | 259 | 228 | 176 | 288 |
| Casey B | 2,176 | 846 | 621 | 425 | 1,574 |

Casey A and B are different observers on the same recordings. Both ratios there fell below 90%. The selected periods, annotation rules and recording conditions differ by archive. The Azores and California data include periods chosen for whale activity. Unmarked clips can contain calls. A mark may span several clips and one clip may overlap several marks. This measures which annotations a fixed review list reaches. It cannot establish how many whales were present, how listeners perceive reversed calls or how many calls a deployed detector would miss.

Our earlier [acoustic comparison](pulse.csv) required the falling templates to beat all simple controls and four Antarctic classifier configurations in every exploratory assessment. **That test failed.** A band energy rule tied at Casey A and the comparison with neighboring bands won at Stellwagen Bank. The classifiers learned a broader set of blue and fin whale labels. The templates target fin whale pulses specifically.

## Replay the Azores test

For the offline checks of the published counts, use Python 3.9 or later in this directory.

```sh
python3 -I verify.py
```

[The raw replay](replay.py) is a separate implementation of the primary comparison. It reconstructs the six forward and backward selections, checks their hashes and recalculates both totals, the shared marks and the random means. It uses no trained model or lab service. Run it in a Python 3.12 environment. The first run downloads about 348 MB into a separate directory. Omit `--fetch` to reuse the files offline.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install numpy==2.2.6 scipy==1.18.1 mseedlib==0.0.10
inputs=$(mktemp -d)
.venv/bin/python -I replay.py --fetch "$inputs"
```

The pinned miniSEED reader emits a deprecation warning. The replay verifies every file against the original digest before decoding. Updated or repacked source files will fail this check. Keep downloaded data outside the repository when contributing.

[Methods, audit and data sources](methods.md) · [All First Signal studies](../README.md)
