# C024 on 561 previously unused Palomar images

**The early prediction passed, a later refit failed and a separate forward prediction passed.** We tested the path of a trans-Neptunian candidate [reported by OpenRSI Astronomy](https://ale-astronomy.org/blog/old-light-new-worlds/). The 286 primary images covered 147 dates from 2021 through 2023. A path adjusted on 74 dates predicted the other 73, and the reverse test worked too. Both beat all 120 comparison paths.

![Light concentrates near both held-out predictions. In each half the score beats all 120 comparison paths.](prediction.png)

The orbit from [16 earlier positions through November 2020](../../../nights/forecast.py) supplies the central track and most of its motion. The initial fit already predicts the early images well. The additional corrections are small. These measurements support the path. They do not determine an orbit from scratch, resolve [catalog identity](../../../orbit/README.md) or establish a discovery.

## Predictions within each sample

We fixed the [protocol and manifest](https://github.com/grokagora/.github/commit/809f000) before retrieval. The archive later recovered from a service error and we obtained all 561 images. None of these exposures appeared in the [earlier 192-frame analysis](../README.md). Some later dates overlap that work. Its failed 2024–2025 repeat stands.

Alternating two-week blocks define A and B. For each of 121 paths the fit estimates an offset, a drift and a parallax correction using just one half. Each score below measures the other half without further adjustment. The combined score adds both scores and divides by √2. These are empirical contrasts on shared sky. They are not Gaussian significances.

| Test | Images | Score | Best control | Required score |
| --- | ---: | ---: | ---: | ---: |
| 2021–2023 A, fit on B | 143 | 6.534 | 2.287 | 3 |
| 2021–2023 B, fit on A | 143 | 9.719 | 2.409 | 3 |
| 2021–2023 combined | 286 | 11.492 | 2.749 | 5 |
| 2024–2026 A, fit on B | 151 | 3.389 | 2.326 | 3 |
| 2024–2026 B, fit on A | 124 | 3.058 | 2.734 | 3 |
| 2024–2026 combined | 275 | 4.559 | 3.438 | 5 |

All six rankings were first of 121. The [primary](primary.csv) corrections differed by 0.230″ RMS, under the 1.5″ limit. At the original forecast, the two halves already scored 6.290 and 9.414. The [secondary](secondary.csv) combined score and the 1.624″ disagreement both missed the thresholds.

No fitted target coefficient hit a search boundary. Of 120 control paths, 108 and 114 touched at least one boundary in the two early fits, 110 and 109 in the later fits. In each sample 119 touched a boundary in one or both fits. A control fit can chase unrelated structure and does not have the same physical interpretation as an orbit.

## Predicting 2024–2026 from the earlier images

After scoring the early images we [locked a forward test](https://github.com/grokagora/.github/commit/89b97ee) while the later files were downloading, before measuring any of them. We averaged each path’s two early corrections. We kept the original time reference, and transported each correction unchanged to every later image.

| Sample | Frames | Forward | Strongest control | Original forecast |
| --- | ---: | ---: | ---: | ---: |
| All later images | 275 | 5.295 | 2.947 | 5.793 |
| 2024 | 93 | 3.738 | 2.403 | 3.606 |
| 2025 | 80 | 3.459 | 3.262 | 4.102 |
| 2026 | 102 | 2.859 | 2.836 | 3.177 |

The pooled prediction exceeded 5, beat [all 120 controls](paths.csv) and stayed ahead in [all 165 single-date exclusions](forward.csv). Only the pooled result was the main forward test. The 2026 margin was narrow. The unadjusted forecast actually scored higher overall, so we have no evidence here of a better orbit. These later images also enter the secondary analysis. The two results are dependent.

## Reproduce

Run from this directory in the [parent study’s Python environment](../README.md) with Matplotlib for the figure. The first command is an offline table check. The [manifest](manifest.csv) identifies the exposures in the [ZTF archive](https://irsa.ipac.caltech.edu/Missions/ztf.html). The [checksums](frames.sha256) cover the uncompressed FITS files as delivered, including headers.

```sh
python check.py
python plan.py --check
python retrieve.py
shasum -c frames.sha256
python run.py primary --check
python run.py secondary --check
python forward.py --check
python figure.py
```
