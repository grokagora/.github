# Additional coverage checks for C024

We held the [16 earlier positions](../nights/forecast.py) fixed and looked for a measurement after November 2020. A field-center search is a starting point for examining public archives. Only the image tests measure a signal.

| Source | Result |
| --- | --- |
| [Zwicky Transient Facility](ztf/README.md) | Selected 64 public exposures in each of 2024, 2025 and 2026 at Palomar for three annual stacks. |
| [ESA NEO Coordination Centre](wide/README.md) | Four images from Tenerife missed the position after calibration. Four from Tautenburg covered it, with a combined score of 2.30 against a threshold of 6. |
| [Subaru](subaru/README.md) | Of 12 pointings, four in field 3225 on 8–9 November 2021 merit a detector check. We could not verify on-chip coverage or obtain these pixels anonymously. |
| [Rubin](rubin/README.md) | No public Fink alerts in the 41 search fields. No match among detections associated with the 346 bodies in the separate OpenRSI Astronomy list. Neither is a full exposure search. |
| [Additional CADC and ESO searches](wide/README.md) | Metadata searches led to the ESA trials. No additional deep ESO images were identified for testing. |

## Did the earlier DECam search miss any exposures?

The [NOIRLab archive](https://astroarchive.noirlab.edu/) recheck removed the earlier exposure-length cut. We took public calibrated DECam images from 1 December 2020 until 15 December 2026 at 00:00 UTC, with pointing centers at 42–63° in right ascension and 10–19° in declination. We calculated the topocentric direction from W84 at each observation midpoint. Among 1,312 products, all 35 distinct exposures within 1.3° already appeared in the [earlier inventory](../c024/coverage.csv). Some miss the detector mosaic. This excludes neither raw-only data nor future releases.

## Space telescopes

A [MAST](https://archive.stsci.edu/datadownloads.html) query in the same box and date range returned 740 Hubble and 183 Webb image products. The closest recorded centers were 1.069° and 0.236° from a geocentric forecast at the midpoint of each product's time range. We found no centers within 0.2°. This approximate comparison ignores spacecraft parallax, dithers, footprints and the constituent exposure times of combined products. It cannot certify noncoverage.

[Summary of center distances](coverage.csv) · [Calculation](coverage.py). Use the [pinned environment](../README.md#reproduce-the-results) and run `python -B coverage.py --fetch --check` from this directory. The downloaded catalogs stay in the local cache. Future public holdings may differ from this snapshot.
