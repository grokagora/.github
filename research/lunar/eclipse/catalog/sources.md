# Did the Apollo stations go dark?

**Yes.** The 4–5 June 1974 eclipse was partial across the lunar disk. The [7 June NASA operations report, PDF p. 153](https://www.lpi.usra.edu/lunar/documents/ALSEP_Performance_Summary_Reports_1974%20.pdf#page=153) records complete darkness at all five Apollo Lunar Surface Experiments Packages (ALSEPs). The [6 December report, p. 334](https://www.lpi.usra.edu/lunar/documents/ALSEP_Performance_Summary_Reports_1974%20.pdf#page=334) confirms both June and 29 November. Reports dated [30 May 1975, p. 180](https://www.lpi.usra.edu/lunar/documents/ALSEP_Performance_Summary_Reports_1975%20.pdf#page=180) and [21 November 1975, p. 352](https://www.lpi.usra.edu/lunar/documents/ALSEP_Performance_Summary_Reports_1975%20.pdf#page=352) confirm total darkness at every station on 25 May and 18–19 November respectively.

## Approximate times and measured temperatures

The [14 June 1974 report, p. 167](https://www.lpi.usra.edu/lunar/documents/ALSEP_Performance_Summary_Reports_1974%20.pdf#page=167) lists approximate station times in CDT. Adding five hours and using [NASA’s ALSEP numbering, p. 34](https://nssdc.gsfc.nasa.gov/misc/documents/b56514.pdf#page=34) gives the following comparison for 4 June.

| Site | ALSEP | Approximate umbra, GMT | [Geometric coverage of entire Sun](../geometry/contacts.csv), UTC |
| --- | ---: | --- | --- |
| Apollo 14 | 4 | 21:15–23:01 | 21:15:43–22:53:54 |
| Apollo 15 | 2 | 21:07–23:28 | 21:07:21–23:20:50 |
| Apollo 16 | 3 | 21:33–23:19 | 21:34:41–23:11:02 |

The entries agree within two minutes. The operational exit estimates run seven to eight minutes later. These approximate times support the local interpretation, with no second-level timing claim.

[Temperature snapshots](snapshots.csv) transcribe [p. 168](https://www.lpi.usra.edu/lunar/documents/ALSEP_Performance_Summary_Reports_1974%20.pdf#page=168) and [p. 169](https://www.lpi.usra.edu/lunar/documents/ALSEP_Performance_Summary_Reports_1974%20.pdf#page=169). AT01 and AT02 are equipment temperatures in °F. The Heat Flow Experiment (HFE) columns preserve the report’s thermocouple labels and kelvin values. Apollo 15’s reported TC12 fell from 351.536 K at 19:11 GMT to 149.550 K at 23:32, then rose to 351.199 K at 01:22 on 5 June. Thermocouples measure their own temperature. [Cable placement matters](https://www.nasa.gov/wp-content/uploads/static/history/alsj/WOTM/WOTM-ThermalEnvrnmnt.html).

## A separate test with archived measurements

The [timing protocol](../heat-test.md) was fixed at 6400695 after examining both 1974 Apollo 15 series. We had also seen the historical snapshots, including Apollo 17’s 23:42 GMT readings on 4 June of 152.216 and 151.038 K. We excluded all snapshots from scoring. [NASA describes two sensor numbering conventions, pp. 2–3](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15hfe_calibrated_arcsav/document/a15_hfe_calibrated_arcsav_descr.pdf#page=2). We keep report labels separate from the [PDS split archive](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/data/split/), where the [surface sensors](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/document/bundle_documentation.md) selected were TC12 and TC22 at Apollo 15 and TC11 and TC21 at Apollo 17.

**Only one of eight test station-dates qualified.** On 6 August 1971, both Apollo 15 minima were within ten minutes of predicted sunlight return, 201 and 258.5 seconds early. Mean absolute timing errors were 229.75 seconds for local geometry, 378.25 for global maximum plus 70 minutes and 4,578.25 for global maximum alone. Local geometry did better on this single date. The protocol required at least three eligible dates and three hits, so the result remains inconclusive.

* On 30 January 1972 each Apollo 15 channel had six readings in the eight-hour window and none within ten minutes of predicted exit.
* Apollo 17 had only three readings per channel in June 1974 and two in November. The gaps span the shadow. The [PDS inventory](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/data/data_index.txt) ends both missions’ split thermocouple records in December 1974. All four 1975 test cases lack data. Uncalibrated counts are outside this comparison.
* On the **development** date 4 June 1974, Apollo 15’s two channels each sampled their minimum of about 143.2 K twice. Both pairs bracketed the 23:20:50 UTC local exit. Sample cadence was about 3.6 minutes, so the tie midpoints 39 seconds early and 11 seconds late do not establish sub-minute accuracy.

[All 766 measurements](hfe.csv) are finite positive kelvin readings within four hours either side of the [NASA full moon](../moons.csv). We retained the sole nonzero flag, 1024 for a time discrepancy, at 12:03:26 UTC on 29 November 1974 in Apollo 15 TC22. PDS timestamps refer to reception on Earth. We compare them directly with lunar UTC, ignoring about 1.3 seconds of signal travel time.

[Minima](minima.csv) includes tied endpoints and signed errors in seconds, observed midpoint minus prediction. A channel needs observations within ten minutes on both sides of exit and more than an hour on each side. Sparse records retain their observed lows for inspection, with blank hits. The decision uses only test dates with both channels eligible and averages absolute errors first across channels, then dates.

Run `python3.12 -IB check.py` here for offline verification. Run `python3.12 -IB hfe.py` first to fetch and verify all four NASA source tables and regenerate both HFE files. Use `--cache DIR` to read existing split tables. The historical snapshots are a manual transcription.
