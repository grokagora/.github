# Do older and newer images support the proposed orbits?

**New Palomar data.** The [prediction on 286 images](late/ztf/motion/README.md) beat all 120 comparison paths in both directions. The fit carried forward to 275 later images passed, although refitting on those later images missed two thresholds. A [catalog and dynamics check](orbit/README.md) found no matching designation in the tested sample. The fitted C023 orbit remained in a 3:2 resonance with Neptune in five ten-million-year simulations.

**15 December 2026 · C024 is the stronger lead.** We tested two candidate objects beyond Neptune already reported by [OpenRSI Astronomy](https://ale-astronomy.org/blog/old-light-new-worlds/). Four additional nights from two telescopes support the proposed C024 path. C023 passed a motion test in 2023 and failed a separate test in October 2025.

These results concern the association of existing observations. Both candidates still need an independent reduction and a check of current identifications. We have made no submission or discovery claim.

## Palomar picked up a signal in 2024 and 2026

In [192 ZTF images](late/README.md) we combined exposures along the predicted path. The annual scores were 8.31, 2.28 and 6.84, respectively, against a threshold of 5. Both passing years beat all 120 comparison paths. Only 2024 also passed in two separate sky regions. **The required 2024–2025 repeat failed.** The 2026 images were a separate test. The next step is a direct motion measurement on [two new nights](late/windows/README.md).

![Three annual stacks along the C024 forecast with the scores for shifted comparison paths](late/ztf/stacks.png)

## Only one of ten later DECam nights passed

In [17 further DECam nights](nights/README.md), C024 passed on six of seven dates in 2018. On 12 October the measured motion over an hour differed from the prediction by 0.102″. These dates lie within the original time span.

Only **30 September 2025** passed among the ten dates after November 2020. A single exposure cannot establish motion. The October peak coincided with light in older images, so we excluded it. We required two later nights and got one. The proposed extension to 2025 remains unverified.

![September and October 2025 DECam images beside older Pan-STARRS images of the same sky](nights/fields.png)

## C024 moved between the two predicted positions

![Two fixed patches on consecutive November 2020 nights show the source moving from one to the other](c024/motion.png)

Before examining the images we fixed the trajectory using nine original measurements and [three possible earlier positions](../followup/README.md). Two calibrated DECam images on 13 and 14 November 2020 showed peaks within 0.42″ of the predictions. They moved 79.90″ in 24 hours and 12 minutes. The measured displacement differed from the prediction by 0.056″. The source at each position disappeared on the other night. None of the 288 shifted comparison paths passed the same requirements. [Test, positions and controls](c024/README.md)

A second telescope, CFHT, adds support on 27 July 2014 and 2 February 2016. Five of six July frames and seven of seven February frames cleared the brightness threshold. Some comparison positions were equally bright, but all such matches also appeared in the fixed-sky reference. [Image calibration, measurements and controls](deep/README.md)

If those measurements belong to C024, its observed span would grow from about 385 days to **2,302 days**. In a separate [consistency check](crosscheck/README.md), we removed the three disputed 2015–16 DECam peaks and refitted the original nine measurements with the four additional nights. The omitted peaks landed within 0.044″, 0.085″ and 0.316″ of the refit. They guided the earlier searches, so this is a retrospective check.

## C023 passed one prediction and missed another

The [C023 trajectory](../lead.md) used 14 original positions plus three earlier catalog measurements. We excluded the December 2017 pair and all test nights.

| Test | Result |
| --- | --- |
| 17 September 2023, 31 DECam exposures | Passed. A source moved over 76 minutes. An unconstrained fit to the original pixels matched the predicted velocity within 0.038″ per hour. None of 20 comparison regions passed. |
| 27 October 2025, two DECam exposures | Failed. The joint score was 2.50 against a threshold of 5. The r image had a nominal limiting magnitude of 21.32, shallower than the 2017 measurements of 22.40 and 22.59. |
| 30 September 2025, one DECam exposure | Tentative. Three of 76 complete comparison windows were at least as strong. A bright neighbor lies within 5″. One exposure cannot establish motion. |

The [DECam report](c023/README.md) includes all five dates examined, detector boundaries, depth estimates and shifted controls. The failed October test limits the case for a 2025 recovery. It does not by itself rule out the orbit.

## An independent survey of much fainter signals

The source team considered single Pan-STARRS images too shallow. We combined measurements across dates along the proposed paths. C023 had usable frames on 22 nights at its best shift and C024 on 14. Both beat all 40 nearby paths, including when alternating groups of nights selected the shifts for each other. [Methods, reference checks and limitations](ps1/README.md)

![Mean Pan-STARRS signals along C023 and C024, with comparison scores](ps1/signal.png)

We also asked whether the shifts measured in those earlier images predicted offsets on the later nights. We locked the [secondary forecast](transfer.md) before comparing the DECam results. The table uses the September grid peak and the two November centroids. These predictions share the original orbit fit and have correlated errors. The test did not change any primary search window.

| Night | Distance from original forecast | Distance from Pan-STARRS-adjusted forecast |
| --- | ---: | ---: |
| C023 · 17 September 2023 | 2.866″ | 0.331″ |
| C024 · 13 November 2020 | 0.412″ | 0.110″ |
| C024 · 14 November 2020 | 0.367″ | 0.146″ |

## Identity and priority

The [Minor Planet Center isolated-tracklet search](itf/README.md) recovered the known LA2749 control and no new matching pair. We checked [SkyBoT](https://ssp.imcce.fr/webservices/skybot/api/conesearch/) on the initial four C024 and two C023 nights with candidate peaks. The [queries](catalog.py) used a 0.1° radius, increased to 0.2° on 13 November 2020 after an empty response. No nominal position was within 81″ in that sample. The [seven subsequent checks](nights/catalog/README.md) found a nearest nominal separation of 28.212″. Some catalog uncertainties were much larger than the search radius, and repeated queries returned different lists of poorly constrained objects. This cannot exclude other identifications.

The test images are independent of the measurements used for our initial fit. We cannot establish what every other researcher has examined. Checksums and local commit order document our workflow. They do not constitute an externally timestamped preregistration. The next useful evidence would be astrometry from a separate reduction of the released images and a designation check by a qualified observer.

## Reproduce the results

Use the per-study instructions above for image retrieval. The [shared trajectory code](trajectory.py) imports the original [orbit model](../orbit/README.md). Python 3.12 and these pinned versions reproduce the calculations. Matplotlib is only needed for figures.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python astropy==8.0.3 numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2
. .venv/bin/activate
python -IB ps1/plan.py --check
python -B deep/check.py
python -IB crosscheck/run.py --check
python -IB transfer.py | diff -u transfer.csv -
python -IB catalog.py
```

The OpenRSI Astronomy team and contributors released the input astrometry under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) at [dataset revision](https://huggingface.co/datasets?search=decam-tno-candidates) `8a4843a7ce89b6bf69aca327899eda2b490d9e92`. Each report identifies the additional archive data and our transformations.
