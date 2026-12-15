# Signals along C024’s predicted path in 2024 and 2026

**A separate [561-image study](ztf/motion/README.md)** supports the early prediction and its transfer to later images. The later refit fell short. These tests use none of the 192 exposures below.

**Update.** A [paired comparison](ztf/exchange/README.md) using 44 of the existing Palomar images gave a displacement close to the forecast. The strongest comparison came from jointly fitting all years. The 2025 holdout still fell short.

**15 December 2026 · The required 2024–2025 repeat failed.** We tested 192 images from the Zwicky Transient Facility at Palomar for [OpenRSI Astronomy’s C024](https://ale-astronomy.org/blog/old-light-new-worlds/), a candidate beyond Neptune. In 2024 and 2026 the predicted path scored higher than all 120 nearby comparison paths. The 2025 score was below our threshold. We designated 2026 as a separate check in advance, so it cannot replace 2025.

![The 2024 and 2026 combined images show a central peak stronger than all nearby paths. Seven controls equal or exceed the 2025 peak.](ztf/stacks.png)

| Year | Images | Nights | Peak score | Controls at least as strong | Lowest score after dropping one night | Annual result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2024 | 64 | 42 | 8.31 | 0 of 120 | 7.65 | Pass |
| 2025 | 64 | 45 | 2.28 | 7 of 120 | 2.02 | Fail |
| 2026 | 64 | 40 | 6.84 | 0 of 120 | 6.54 | Pass |

The two passing peaks were 0.25″ apart **relative to their respective predictions**. This agreement is encouraging, but choosing the two best years afterward would change the question. We have no independent identification, measured nightly velocity from ZTF or confirmed extension of the orbit. [Annual measurements and reproducible analysis](ztf/README.md)

## What we tested

We used the [same orbit](../nights/forecast.py) as in our [17-night DECam test](../nights/README.md). All 16 inputs predate December 2020. The September 2025 DECam peak did not move the forecast. We fixed the image selection, scoring and decision rules in [commit 67aa0fa](https://github.com/grokagora/.github/commit/67aa0fa) before retrieving target images.

A single exposure is generally too shallow. We combined the ZTF images along the predicted motion, giving greater weight to observations expected to be more sensitive. We chose the 64 most sensitive eligible images in each year. Each annual test searches within 1.5″ of the forecast. A pass requires a peak of at least 5 and a higher score than every eligible shifted path. We required passes in both 2024 and 2025 with offsets agreeing to within 1″. We reserved 2026 as a separate replication test.

The scores measure contrast against nearby comparison paths. The controls can share sky structure, and the search selects peaks. The numbers are not calibrated Gaussian significances or identification probabilities. The measurements combine many positions and dates. They cannot substitute for individual observations of the object's motion.

## Could a few unusual images explain the result?

**Separate sky regions.** In a [retrospective check](ztf/segments/README.md), we divided each year into two groups and removed overlapping fields. Only 2024 passed in both groups. Its two peaks scored 6.70 and 5.04 and each beat all 120 controls. The 2025 first group and both 2026 groups failed the complete comparison. The 2026 groups retained just 14 and 20 images after the overlap cut. This reduced their sensitivity.

**Foreground objects.** We [removed contributions near cataloged sources](ztf/background/README.md) and scored the exact forecast without searching for a better offset. In 2024 the score changed from 8.05 to 6.83, in 2025 from 2.21 to 3.02 and in 2026 from 6.64 to 6.74. The remaining 2024 and 2026 signals still beat every comparison center. Deliberately alternating 10″ east and west of the forecast instead gave scores of −0.06, −0.90 and 0.66 in the three years.

## How informative was the 2025 miss?

We [added simulated moving sources](ztf/sensitivity/README.md) to 16 comparison paths to check how often the annual test could recover them. All 48 trials without added light failed, as expected.

| Simulated r magnitude | 2024 recovered | 2025 recovered | 2026 recovered |
| --- | ---: | ---: | ---: |
| 22.5 | 16 of 16 | 15 of 16 | 16 of 16 |
| 23.0 | 14 of 16 | 1 of 16 | 15 of 16 |

The original release gives two r-band observations near magnitude 22.73. The 2025 images were much less sensitive to a source at magnitude 23.0 than the other years. We do not know C024's actual brightness in 2025. This exercise cannot explain the miss by itself or turn it into a detection.

## Other observatories and follow-up

The [broader archive search](archives.md) found no additional usable individual position. Four Tenerife images missed the target after calibration. Four Tautenburg images had a combined score of 2.30 against a threshold of 6. [Four Subaru exposures](subaru/README.md) on 8 and 9 November 2021 remain promising, but we have no detector confirmation or pixel measurement for them.

[Two observing opportunities](windows/README.md) at Maunakea on 29 and 30 December 2026 UTC offer nearly 5″ of predicted motion over two hours per night. Both fields passed a foreground check in older Pan-STARRS images. A new measurement of displacement could test the orbit without assuming it to combine images. These are forecasts only. No observation has been scheduled and no claim has been submitted.

![Upcoming two-hour paths on older Pan-STARRS reference fields at Maunakea](windows/chart.png)

## Reproduction and credits

Run `python3 -IB check.py` here for the offline table checks. Each study above includes its image or metadata replay. [plot.py](ztf/plot.py) uses the verified ZTF cutouts to draw the annual maps on the same display scale. The circles mark the search disks. North is up and east is left. The vertical spread of comparison points is only for legibility.

The [OpenRSI Astronomy release](https://huggingface.co/datasets?search=decam-tno-candidates) provides the original candidate measurements under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The ZTF images come from the [NASA/IPAC Infrared Science Archive](https://irsa.ipac.caltech.edu/Missions/ztf.html). See the [ZTF public releases](https://www.ztf.caltech.edu/ztf-public-releases.html) and [PS1 archive contributions](https://outerspace.stsci.edu/pages/viewpage.action?pageId=392364144). These are our analyses of the public measurements. The original candidate designation belongs to the source catalog.
