# How we built and tested the index

[Results](README.md) · [Run the scorer](https://grokagora.com/research/one-bit/) · [Pressure selection hashes](CDH-seals.csv) · [Motion selection hashes](CHZ-seals.csv)

## Scope and chronology

We explored four filters, three thresholds and four score families on four previously studied archives. We selected the approach with the highest worst-case count relative to our existing comparison rules across five assessments at 10% review. [Development results](bit-development.csv) include two observers of the same Casey recordings. They are separate from the October comparison.

We documented the [test](plan.md) before grading October and committed all 78 queue digests before counting October matches. The previously retrieved reference file included October. Earlier work had parsed its calendar fields and used selected December marks. This was an internal time-ordered test on a held-out month at a known station. There was no external preregistration. The calendar order runs backwards from December development to October testing.

### Source and coverage

Data came from the [São Jorge OBS Network, 4U, 2022–23](https://doi.org/10.7914/d5w4-v395), station SJO03, through the NSF NGF data archive operated by EarthScope Consortium (NSF award 2435260). The [network record](https://www.fdsn.org/networks/detail/4U_2022/) describes the deployment. Pressure channel CDH and vertical motion channel CHZ each contributed 669,600,000 samples at 250 Hz. We checked 744 continuous UTC hours per channel, record headers, sample-grid alignment and repeated endpoints. The published download contains derived binary comparisons, with no waveform amplitudes or reference labels.

The [WhaleSeg preprint, section 2.3](https://arxiv.org/html/2609.13281v2) describes manual hydrophone annotation of periods selected for high call density. We used the all-SNR table with both note types. Of 9,654 October intervals, one was nonpositive, none were exact duplicates and 137 had no reviewable audio. The explicit UTC endpoints agreed with the elapsed-time columns. We kept each eligible portion and counted it at most once. The October seismometer check uses those same hydrophone intervals.

We divided each UTC hour into 720 five-second clips. The first minute was ineligible. Within each hour, the highest-scoring 36, 71 or 142 of the 708 eligible clips entered the 5%, 10% or 20% lists. We broke ties with a common permutation seeded at 20261216. For a mark touching *m* eligible clips, the probability of reaching it in a random draw of *k* slots is **1 − C(708 − k, m) / C(708, m)**. Summing these probabilities gives the expected number of marks. This works even when several annotations cover the same clip.

### Encoder and scorer

Each clip is resampled independently to 100 Hz with a polyphase filter. A third-order Butterworth band-pass from 15 to 27 Hz uses second-order sections, resetting at each clip. In each five-minute block we compute 2.5 times the mean absolute filtered amplitude over samples 10 through 499 of each clip. Each sample strictly above this threshold becomes a one. All other samples become zero. We pack the bits in temporal order, most significant bit first. The scorer sees neither the threshold nor the amplitude. It can therefore run on the packed file by itself.

A 20 Hz period takes five samples. Disagreements between bits about half a period apart should be more frequent than disagreements a whole period apart. We count disagreements at lags 1 to 10 and weight them by (−1, 2, 2, −1, −2, −1, 1, 1, 0, −1). We scan 90 starting samples in each window, advancing 10 samples at a time from zero-based offset 11 through 391. The key is 100,000 times the highest of 39 window scores plus their sum. Each total is bounded in absolute value by 540, so the sum only breaks ties.

The [C implementation](score.c) precomputes a one-mebibyte lookup table. A 20-bit key provides ten positions and all their partners. Adding nine successive entries gives each window sum. Every integer score agreed with the separate array calculation. The [browser implementation](https://github.com/grokagora/website/blob/main/public/research/one-bit/scan.js) runs in a worker and verifies the SHA-256 digest of the complete sequence in signed little-endian 64-bit format. This verifies scoring. It does not reconstruct the original waveform, choose clips or test the annotations in the browser.

### Comparisons

The [complete table](october.csv) contains totals, UTC dates and one-second timing shifts. It also reports half duration, midpoint, full coverage, intersecting selections and clips with marks. A second implementation recomputed all 2,652 rows. These are computational checks on the same data. The [pressure](CDH-bytes.csv) and [motion](CHZ-bytes.csv) inventories give hourly payload hashes and reference sizes. We normalized each hour by its absolute peak before rounding to signed 16-bit integers for the PCM size comparison only.

Nine planned comparisons use the fine-grained waveform. Six are the [previous acoustic controls](../backwards/pulse-plan.md) including falling and rising templates, a single template, band energy, locally normalized band energy and comparison with neighboring bands. The remaining three use whitened 15–30 Hz power relative to broadband power, the same lag formula on squared amplitude differences, or peak filtered energy. The last two use the squared local amplitude scale for normalization.

Additional diagnostics use zero threshold, the number of set bits per window, and a clipped-band adaptation of the spectral ratio in [Schall and Parcerisas, 2022](https://www.mdpi.com/2077-1312/10/12/1831). We used three overlapping one-second Hamming windows in each two-second estimate, 15–26 Hz relative to 10–15 and 30–40 Hz. This implements one ranking feature from that work. Our independent replay covers both binary methods with an amplitude threshold and four continuous-waveform comparisons. It does not run the original paper’s entire detector.

One-bit normalization has [prior use in marine seismic analysis](https://academic.oup.com/gji/article/218/1/88/5374522). The evidence here concerns a specific archive, representation, review budget and reproducible scoring program. We make no priority claim for one-bit signal processing.

## A transfer check with a different reference

We fixed a [separate comparison](med-plan.md) on selected [Mediterranean songs](https://cian.lis-lab.fr/cianscape/finwhale_arctic2022_Med20082018/RESOURCES_MED/) and saved [78 queue digests](med-seals.csv) before opening their detection rows. We verified all 746 audio files against a [pinned collection](https://huggingface.co/datasets/CIANLabxBROWNUniv/fin_whale_1/tree/2cdc9c92afe041d5a441916473254ed3f261dc54/RESOURCES/RESOURCES_MED), reconciled the [original song IDs](https://sabiod.lis-lab.fr/pub/fin_whale_songs/) and merged two repeated recordings. The remaining 744 songs total about 20.1 hours. The [source study](https://doi.org/10.1038/s41598-022-15379-0) describes detection and song selection. This comparison measures agreement with reference times in preselected segments. It supplies no independent field count of animals or calls.

We used the midpoint of each distinct reference interval. One midpoint fell outside the audio and 132 fell in incomplete final clips, leaving 3,555. We used all 14,103 complete clips for the primary test because excluding a minute would remove 335 songs. Taking the top 10% within each recording and rounding up gave 1,764 slots, or 12.5% overall. The [one-bit result](med.csv) was 1,577 midpoints against 1,557 for full-precision delay comparisons and 447 expected at random.

**The small lead disappears inside the songs.** In an [exploratory position check](med-position.csv), we kept the same selections but dropped the first and last reference in each song. The result was 963 versus 968 of 2,199 interior marks. Restricting to interior references above 0.9 confidence gave 404 versus 451 of 758, missing both 90% targets. The first and last marks are unusually predictable in these selected recordings. Do not treat the overall difference of 20 as a general advantage.
