# Three earlier positions consistent with candidate C023

We found three measurements in the [NOIRLab Source Catalog DR2](https://datalab.noirlab.edu/data-explorer?showTable=nsc_dr2.meas) that agree with the predicted track of the OpenRSI Astronomy candidate C023, also labeled DBT004. All three are in exposures for which the source release predicted coverage but listed no detection. The measurements already exist in a public catalog. The proposed association with C023 is the result to test.

| UTC date | NSC measurement | Band | Magnitude | East offset | North offset |
| --- | --- | --- | ---: | ---: | ---: |
| 2016-07-22 | c4d.553898.41.153 | z | 22.28 ± 0.17 | −7.08″ | −3.79″ |
| 2017-10-25 | c4d.690572.37.416 | r | 22.59 ± 0.10 | −3.55″ | −1.87″ |
| 2017-10-25 | c4d.690578.32.954 | r | 22.40 ± 0.10 | −3.59″ | −1.88″ |

Offsets are measured minus predicted positions. Over 15.43 minutes the October pair moved 1.01″. The observed and predicted displacement vectors differ by 0.034″. The July 2016 source lies 8.03″ from the earlier prediction, whose stated uncertainty is 16.49″. A single source cannot establish motion on that night.

## How we matched the positions

We selected the three 2016 and 2017 exposures. Two August 2018 coverage rows also precede the first listed detection and fall outside this test. The [predictions](predictions.csv) come from rows 64, 130 and 131 by exposure index in `bodies/C023/decam_coverage.csv` in the [OpenRSI Astronomy team's DECam candidate release](https://ale-astronomy.org/blog/old-light-new-worlds/), revision `8a4843a7ce89b6bf69aca327899eda2b490d9e92`. We extracted nine columns under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The release also names an unresolved G37 tracklet, LA2749. The source team's candidate label carries no official designation.

We queried the [Astro Data Lab](https://datalab.noirlab.edu/docs/manual/UsingAstroDataLab/ServiceInterfaces/QueryManager/QueryManager.html) on 15 December 2026. [The catalog extract](catalog.csv) contains 18 rows from a 0.015° cone around the 2016 prediction and 422 rows from a 0.07° cone around the first 2017 prediction. The latter query restricts CCDs to 32 and 37, flags to zero and r magnitude to 21.54–23.54. The script joins the NSC object and measurement tables by object ID. Cone queries operate on object positions. The actual tests use individual measurement positions.

Within each exposure, we required zero flags and a magnitude within one magnitude of predicted V. This is a loose brightness filter across different bands. The search radius was twice each quoted positional uncertainty. We required each matched object to have just one NSC detection. The [match table](matches.csv) uses the source release's mid-exposure modified Julian dates. Right ascension and declination are in degrees. Their reported uncertainties and the offsets are in arcseconds.

## How often did other positions match?

We compared the two October images at the target and at 74 shifted locations. Centers are 32″ apart on a 15 × 5 grid. Each 15.34″ search radius leaves neighboring windows disjoint. We compared every eligible pair in each window and accepted a motion mismatch of at most 0.4″. This tolerance is roughly three times the quadrature sum of the two target measurements' reported uncertainties per coordinate.

Of the [74 control windows](controls.csv), 37 contained eligible detections in both exposures before the single-detection cut. Even without that cut, none matched the predicted motion. The closest competing displacement differed by 0.600″. The thresholds were selected after inspecting the target. Neighboring fields share image quality and sky conditions. The controls measure local confusion only and provide no calibrated probability of a false association.

A two-pass [JPL small-body identification query](https://ssd-api.jpl.nasa.gov/doc/sb_ident.html) from observatory W84 covered ±0.1° in each coordinate around each night's first match. On 15 December 2026, the search returned only 2011 US412 at 179.8″ separation for 2016 and no objects for 2017. We restricted the query to trans-Neptunian objects and Centaurs. Unlinked observations, uncertain orbits and other orbital classes remain possible.

## Reproduce the checks

From the repository root, the default check uses Python 3.12 and the saved CSVs. It requires no network connection.

```sh
python3.12 -I research/astronomy/c023/run.py --check
```

To repeat the online checks, set `DATALAB_TOKEN` to the public `ANON_TOKEN` from the [Astro Data Lab client](https://github.com/astro-datalab/datalab/blob/master/dl/Util.py). The online run uses curl, verifies the source release and NSC rows, and prints current JPL matches. Catalogs may change.

```sh
python3.12 -I research/astronomy/c023/run.py --live --check
```

The exact spatial and time constraints are in [run.py](run.py). Omit `--check` to rewrite the two derived tables. No commands submit observations.
