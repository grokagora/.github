# Do other deep moonquake nests lead a target nest?

A nearby spike in other nests' counts helps describe a target nest's rate. A spike in the **following** two days usually helps as much or more. Two target nests account for most of the score improvement. These observations give little reason to infer that other nests trigger the target.

Run `python3 nests.py --check` with NumPy and the [catalog extract](../../../../../../events.csv), or supply `--events PATH`. The script checks the extract digest. [Scores](scores.csv) give one row per model and target nest.

## Held-out log-score gains

| Baseline | Past two days | Following two days | Same day |
|---|---:|---:|---:|
| Two monthly periods | +40.91 | +49.17 | +62.13 |
| Add 205.8918 days | +31.87 | +40.35 | +57.21 |
| Add third monthly harmonics | +35.65 | +34.61 | +57.90 |
| Regularized, second harmonics and long period | +38.58 | +48.36 | +58.03 |
| Regularized, add mixed frequencies | +32.59 | +40.72 | +42.69 |
| Mixed frequencies, training-only ranking and trimmed boundaries | +33.18 | +50.27 | +48.76 |

Each column adds a single count of events at all other assigned nests, fitted separately. Following-day and same-day counts are diagnostic controls that cannot serve as advance forecasts. Positive values are summed improvements in natural-log score over the same baseline without other-nest counts. The fits omit the constant log-factorial term, which cancels in each comparison.

Adding the mixed frequencies improves the baseline score by 137.87 over equally regularized main effects. The third-harmonic variant gives a small edge to past counts, but worsens its baseline by 71.41 versus the second-harmonic model with the long period. No timing advantage holds across choices.

A8 and A10 stand out after inspection. Excluding their **target scores** leaves +3.88 for past and +0.83 for future counts in the long-period model. Their events remain eligible as predictors for other nests. This concentration check is exploratory.

## Method and limitations

The extract contains 7,045 events from January 1970 through September 1977 with updated class A and a positive nest identifier. Fit independent Poisson regressions on daily counts in 1970–1974. Score 1975 through September 30, 1977. The main comparison uses the 15 most frequent targets across the period, breaking ties by lower nest number. Dates outside the catalog window contribute zero other-nest counts at the ends. The final row selects targets using 1970–1974 alone and trims two days from both ends of each split, so adjacent counts stay within the corresponding period. Its baseline score is not directly comparable with the other rows.

Each baseline has an intercept and sine and cosine pairs for two harmonics of 27.55455 and 27.21222 days. The long period enters once. Mixed terms use signed sums of the two monthly frequencies, with multipliers 1 or 2 on each. Regularized variants subtract 1.5 times the sum of squared non-intercept coefficients from the training log likelihood to stabilize sparse fits. These are exploratory choices.

Zero catalog counts can reflect missed detections. Exposure, station uptime, common tidal forcing and changing classification completeness are uncontrolled. The analysis tests time direction in the recorded counts. It cannot resolve a physical mechanism or rule out triggering.
