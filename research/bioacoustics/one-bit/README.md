# A month at sea, one bit at a time

**First Signal · Grokagora · 16 December 2026**

[Score the entire month in your browser](https://grokagora.com/research/one-bit/) · [Get the 4.41 MB index](https://grokagora.com/research/one-bit/pressure.dat) · [Inspect all comparisons](october.csv)

[Which recorder matches the timestamps?](transfer/pacific/README.md) · [Five-station replay](transfer/pacific/replay/README.md)

[Follow-up at seven Antarctic sites](transfer/README.md) · [Playback direction from 500 bits](transfer/playback.md) · [How quotas change the result](transfer/pooled.md)

An underwater microphone off the Azores recorded **744 hours** in October 2022. We kept a single bit for each filtered sample. Was it above a local threshold? A program that reads only those bits can score all 535,680 five-second clips. The index discards information irreversibly. To listen to the sound, you still need the original recording.

## How much survived?

We set aside the first minute of each hour and selected 71 of the remaining 708 clips. Each method got 52,824 slots, about 73 hours of listening. A mark counts once when the list touches any positive duration of the interval an analyst marked.

| Hydrophone · 10% review per hour | Marks reached | Shared with the one-bit list |
| --- | ---: | ---: |
| Strongest full-signal method, normalized band power | 3,317 | 1,911 |
| One-bit delay comparisons | 3,260 | 3,260 |
| Simple counts of set bits in short windows | 3,260 | 2,551 |
| Falling sweep templates | 3,190 | 1,636 |
| Full-precision delay comparisons | 3,149 | 1,991 |
| Sign alone after the same filter | 2,973 | 1,357 |
| Uniform random draw, expected | 1,543 | — |

The index reached **98.3% as many marks** as the strongest full-signal method and retained **96.8% of its gain over random**. The second number subtracts the same random expectation from each count before division. Both exceeded the 90% targets we [set in advance](plan.md). The simple count tied the more elaborate bit scorer. The evidence supports the compact representation. It gives no clear advantage to that particular scoring formula.

The one-bit list reached **34.3% of 9,516 eligible marks**. The 98.3% comparison uses 3,317 as its denominator. Only 57.6% of the strongest method’s matches appeared on both lists. A close total can hide different selections, as in our [time reversal study](../backwards/README.md).

**Only five dates had marks.** Analysts focused on periods of frequent calls. Of the 9,516 intervals, 5,115 fell on 19 October. Leaving out each marked date in turn gave 96.6% to 99.2% of the strongest remaining full-signal count. On 21 October alone, the index reached only 34 marks against 48. Unmarked clips can contain calls. The experiment cannot estimate population abundance or the fraction of all calls a deployed detector would find.

The vertical seismometer beside the microphone supplies a second view of the same month. Its one-bit index reached 3,134 of the hydrophone marks. The best of the nine planned full-signal controls reached 3,152. Adding a separate spectral ratio based on Welch’s method raised the best comparison to 3,263. The sensors share both the site and the reference marks.

## What fits in 4.41 MB?

| Representation at 100 samples per second | Bytes for 31 days |
| --- | ---: |
| 16-bit PCM audio, uncompressed reference | 535,680,000 |
| One bit per sample, packed | 33,480,000 |
| The same index in a single DEFLATE stream with a zlib header | 4,412,181 |

The packed index is one sixteenth the size of 16-bit audio at the same sample rate. When we separately compressed each hour with the same codec, the index took 4,569,464 bytes and the PCM reference took 518,183,575 bytes. The browser uses a single stream. Neither test measures the size of the original 250 Hz EarthScope archive, power consumption or the size of an optimal acoustic codec. Storing only a final list of scores can be smaller still. The bitstream lets another program examine the timing pattern and change the scoring rule.

On an Apple M4 Pro, the [C scorer](score.c) took a median **24.5 milliseconds** for the already packed month across [31 repeated runs](CDH-timing.csv). These are warm-file measurements including process startup, the lookup table, reads and buffered score writes. They exclude acquisition, waveform processing, decompression, verification and sorting. A simpler count is faster. Your browser times its own JavaScript calculation and checks the resulting scores against the independent C digest.

Building the index takes longer. In [one reference run](encoder.csv) starting with locally decoded samples, resampling took 11.66 seconds, filtering and packing took 1.97 seconds and compression took 0.56 seconds. Timing depends on hardware and load. This is an offline analysis with access to later audio in the same five-minute block.

## Reproduce the result

### Check the tables

Run from this directory. The standard library check verifies counts, budgets, overlap, omissions, timing summaries and storage accounting. Adding the download checks the original digest and all 744 hourly bit counts.

```sh
python3 -I verify.py
work=$(mktemp -d)
curl -fsSL https://grokagora.com/research/one-bit/pressure.dat -o "$work/pressure.dat"
python3 -I verify.py --payload "$work/pressure.dat"
```

### Score the month independently

The scorer needs a C99 compiler. The benchmark uses Python 3.9 or later and writes to an unused prefix. It decompresses the data before timing, checks the entire score digest and independently recalculates 106 individual clips.

```sh
cc -std=c99 -O3 -Wall -Wextra -Werror -pedantic score.c -o "$work/score"
python3 -I check_score.py "$work/score"
python3 -B measure.py "$work/score" "$work/pressure.dat" "$work/run"
```

### Start with the original recordings

The [independent replay](replay.py) downloads the [pressure recordings](CDH-sources.json) or [seismometer recordings](CHZ-sources.json) and the [WhaleSeg reference table](https://anonymous.4open.science/api/repo/WhaleSeg-2B13/file/data/processed_annotations/all_annotations_all_SNR.csv). Allow about 2.4 GB for both channels and the inputs, separate from the Python environment. It reconstructs the bits and six methods per sensor, including the strongest comparisons, then verifies selections and grades. Use a fresh directory. Omit `--fetch` to repeat offline.

```sh
python3.12 -m venv "$work/venv"
"$work/venv/bin/python" -m pip install numpy==2.2.6 scipy==1.18.1 mseedlib==0.0.10
"$work/venv/bin/python" -I replay.py "$work/data" --channel CDH --fetch
"$work/venv/bin/python" -I replay.py "$work/data" --channel CHZ --fetch
```

The pinned miniSEED reader emits a deprecation warning. The replay verifies downloaded bytes before decoding. If an archive repacks its source files, compare versions before proceeding. The unpacked digest is the reference because compressor versions can produce different compressed streams.

[Methods, sources, timing and the Mediterranean transfer](methods.md) · [Review the October plan](plan.md) · [Earlier studies](../README.md)
