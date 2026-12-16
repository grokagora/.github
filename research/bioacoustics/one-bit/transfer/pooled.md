# What changes when a monthly review budget can move between hours?

The October pressure study used 71 clips per hour after setting aside each hour’s first minute. The same budget of 52,824 five-second clips can instead be assigned across longer windows. We independently recomputed the original lag and density scores from the published binary index. The [pressure replay](audit_pressure.md) reproduced the two learned scores from that index and their fixed numerical model parameters. No October timestamps or labels were used to assign slots. All results below are exploratory.

| Score | Hourly | Six hours | UTC date | Month | Month midpoint | Month complete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed lag comparisons | 3,260 | 3,718 | 4,660 | 8,842 | 8,003 | 4,562 |
| Short-window bit counts | 3,260 | 3,687 | 4,687 | 8,771 | 7,775 | 4,162 |
| Learned clip | 2,907 | 3,109 | 3,535 | 7,023 | 5,868 | 3,431 |
| Learned context | 2,806 | 2,932 | 3,362 | 8,078 | 7,503 | 5,462 |

The first four columns count any positive overlap among 9,516 eligible analyst marks. The last two require the mark’s midpoint or all its eligible duration. Monthly fixed lag ranking reaches more distinct marks than the learned model. The context model fully covers 900 more. Assigning hourly quotas from the learned context model but filling each quota by fixed lag score reaches 8,960 marks with 5,647 fully covered. Filling those quotas by bit count reaches 8,962 with 5,649 fully covered. The two-mark difference is too small to support a preference.

## Where the budget went

The source has eligible marks in just 80 of 744 hours. The first is at 20:11:31.710 UTC on 17 October and the last ends at 18:44:13.950 UTC on 21 October. This does not establish that people inspected all audio in those hours or that any unmarked hour was quiet.

| Date | Hours with marks, UTC start inclusive | Marks | Fixed lag slots on date | Fixed lag hits | Context slots on date | Context hits |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 17 October | 20–23 | 797 | 2,528 | 728 | 3,133 | 588 |
| 18 October | 00–08 | 1,347 | 3,242 | 1,210 | 4,257 | 1,057 |
| 19 October | 00–23 | 5,115 | 6,236 | 4,732 | 8,847 | 4,594 |
| 20 October | 00–23 | 2,166 | 5,399 | 2,121 | 7,117 | 1,812 |
| 21 October | 00–18 | 91 | 3,507 | 51 | 3,448 | 27 |

The 80 hours with eligible marks contain 56,640 eligible clips. Equal quotas spend 5,680 slots there. Monthly fixed lag ranking spends 17,485 and monthly context ranking spends 22,399. With those hourly allocations and otherwise random ordering, the expected numbers reached are 1,542.72, 4,875.95 and 5,941.75 respectively. These expectations account for marks spanning multiple clips. Monthly context leaves 78 hours entirely unreviewed and fixed lag leaves three. None of those hours has an eligible mark in this archive. A new field survey might miss unusual calls in the omitted hours.

After removing each marked date in turn, rebuilding the selections on 30 days and restoring the same cost of 51,120 clips for each method, pooled fixed lag reaches 91.66–93.71% of the remaining marks. Its count is 2.49–2.79 times that of the hourly rule and 1.059–1.149 times that of the pooled context model. This checks dependence on individual dates. All analyses still use the same site, selected labels and one month. They cannot measure field sensitivity, wild population counts or false-positive rates.

## Reproduce

Use the [pressure replay](audit_pressure.md) environment and set `models` as described there. The optional `--results` directory contains the original `allocation.csv` and `allocation-seals.csv`. Omit that option to generate the full analysis without reference outputs.

```sh
models=$PWD
results=$PWD
work=$(mktemp -d)
curl -fsSL https://grokagora.com/research/one-bit/pressure.dat -o "$work/pressure.dat"
curl -fsSL https://anonymous.4open.science/api/repo/WhaleSeg-2B13/file/data/processed_annotations/all_annotations_all_SNR.csv -o "$work/all.csv"
python -I audit_pressure.py "$work/pressure.dat" "$models" --save "$work"
python -B audit_pooled.py "$work/pressure.dat" "$work" "$work/all.csv" "$work/october-cross.csv" --results "$results"
python -B pooled_days.py "$work/pressure.dat" "$work" "$work/all.csv" "$work/pooled-days.csv"
python -B pooled_dates.py "$work/pressure.dat" "$work" "$work/all.csv" "$work"
python -B pooled_omit.py "$work/pressure.dat" "$work" "$work/all.csv" "$work/pooled-omit.csv"
```

All 18 original learned selection hashes and 18 October grade rows matched. The output `october-cross.csv` includes the 31 dates, all allocations and rankings, at 5%, 10% and 20%. The table `pooled-days.csv` gives 12 quota windows beginning at 00:00 UTC on 1 October, with costs adjusted in the final short block. The summaries `october-hours.csv` and `october-exposure.csv` cover all 744 hours and summarize exposure at 10%. The omission analysis in `october-omissions.csv` keeps selections unchanged while dropping outcomes, so remaining costs can differ. The stricter `pooled-omit.csv` reallocates the same cost after excluding each date while preserving the original tie order. All scoring is offline.
