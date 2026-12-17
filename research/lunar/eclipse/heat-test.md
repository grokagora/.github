# Does the cable get coldest when sunlight returns?

The 1974 Apollo 15 cable readings on June 4 and November 29 guided this test. They are exploratory. We have seen historical summaries and metadata about the archive and expect some missing records. The remaining PDS temperature values are reserved for this check, separate from the seismic ranking. The contact geometry uses no temperature measurements.

Predict that the coldest point in a surface cable temperature record falls within 10 minutes of the **end** of complete geometric occultation at its site. Use the site predictions below in UTC, ignoring atmospheric light, refraction and thermal inertia. Compare with NASA's global time of maximum eclipse and with a fixed delay of 70 minutes after that maximum, approximating the two known Apollo 15 delays. Use the following previously untested station dates including the ones likely missing.

| Eclipse | Apollo 15 | Apollo 17 |
| --- | --- | --- |
| 1971-08-06 | 21:03:18 | before deployment |
| 1972-01-30 | 12:07:33 | before deployment |
| 1974-06-04 | development | 23:33:38 |
| 1974-11-29 | development | 16:38:06 |
| 1975-05-25 | 06:55:53 | 07:09:35 |
| 1975-11-18 | 23:43:59 | 23:54:13 |

Use the [PDS split data and cable positions](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/document/bundle_documentation.md). Select Apollo 15 TC12 and TC22 as in development and Apollo 17 TC11 and TC21, the two surface channels there. Use temperatures from the split archive as given, with no interpolation. Keep finite positive absolute temperatures and report flags, including any uncalibrated data separately. Restrict to ±4 hours around the NASA full moon. For timing require at least one sample on either side of the predicted contact within ten minutes and at least one sample more than an hour on each side. Missing coverage remains missing.

Use the midpoint between first and last occurrences of the absolute minimum for ties. Report the endpoints and all offsets. Average absolute errors within a station-date before averaging across station-dates. Count a station-date as a hit only when both sensors qualify and each is within ten minutes. Require three or more hits from at least three eligible station-dates and at least 75% of eligible station-dates. Separately report whether geometry improves on the 70-minute baseline. A thermometer records its own temperature. No ground temperature or physical source classification follows from this test.
