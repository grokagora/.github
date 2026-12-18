# A magnetic excursion on the way to the Apollo 15 central station

On August 1, 1971, the lunar module pilot [reported approaching the magnetometer](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473431) at about 17:08:31 UTC. The [next day's mission report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=141) states that the instrument recorded the field of a portable life support system during EVA 2. It gives no precise time for that observation.

The magnetometer's largest valid field magnitude that day was **50.53 nT at about 17:09:28**, during the approach. Across 285,823 valid vectors, the daily median was 8.83 nT. The next 60-second comparison centered on the [central station level report](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473643) at 17:10:43 had a maximum of 11.48 nT. The corresponding interval centered on the second check at 17:28:30 reached 11.67 nT. The strong magnetic episode preceded the central station observation.

[Checking the other station channels](continuity.md) shows that the station was transmitting throughout the gap. A separate check on the magnetic steps supports a change of measurement scale after the gap.

## What the archive can establish

The [correction tape](https://spdf.gsfc.nasa.gov/pub/data/apollo/apollo15_alsep/lunar_surface_magnetometer_lsm/0.3-sec_magnetic_vectors/PSFP-00162_DD015780_31-JUL-71.tar) reports Y falling to −39.12 nT by 17:08:56.1. The next 106 vectors are explicitly marked missing. The first valid measurement after the gap has Y = −49.06 nT at 17:09:28.4, with field magnitude 50.53 nT. The cause of the gap and the true maximum remain unknown.

The station accepted octal command 123 at 17:09:33.831. This [changes the magnetometer range](https://www.ibiblio.org/apollo/Documents/ALSEP_Console_Handbook.pdf#page=154). Both negative observations above precede the command. An abrupt change at the command and a subsequent reversal to +32.68 nT in Y warrant caution. More range commands follow at 17:12:05.974 and 17:12:14.426. The nearby seismic tape carries these command receipts, independently of the magnetic tape.

Using a descriptive threshold of 25 nT chosen after inspection, 41 of the day's 45 above-threshold samples fall between 17:08:54.9 and 17:09:45.0. Twenty-four precede the command. Consecutive samples share one excursion. This is a plausible time for the historically reported backpack response. The signal cannot isolate the magnetic source, recover a walking path or establish who or what shaded the solar cells.

## Data checks

The [NSSDC catalog, Table 5-20](https://pds-geosciences.wustl.edu/Lunar/urn-nasa-pds-apollodoc/document_common/catalog_lunar_mission_data_at_nssdc.pdf#page=124) lists full-rate and filtered products. The [data handbook](https://pds-geosciences.wustl.edu/Lunar/urn-nasa-pds-apollodoc/document_common/apollo_scientific_experiments_data_handbook.pdf#page=139) describes 36-bit time words and 18-bit sign-magnitude field components in units of 0.01 nT, with 999.9 on every axis marking missing vectors. X points outward, Y east and Z north.

The decoder removes physical and internal block headers in this tape copy, then reads 500 vectors per logical record. Millisecond time words count January 1 as day one. The observed 150.935–150.936-second record spacing around the visit gives approximately 0.30187 seconds per vector. The script resets to the next recorded timestamp at each record. The exported millisecond labels indicate reconstructed sample positions. Human speech and event times have lower precision. No clock shift was fitted.

The separate [filtered and decimated tape](https://spdf.gsfc.nasa.gov/pub/data/apollo/apollo15_alsep/lunar_surface_magnetometer_lsm/sample_decimated_data/PSFP-00207_DD016170_31-JUL-71.tar) has the same source observations. At station 8, 689 filtered vectors match a valid full-rate time within 0.2 seconds. Per-axis correlations are 0.912, 0.908 and 0.963. This supports the decoding. The filtered product contains values inside the full-rate gap, which we exclude from the comparison.

Run `python3.12 field.py --check` to fetch both checksum-pinned NASA files with curl, decode them using the standard library and compare the five CSVs byte for byte. Omit `--check` to write the tables. The two excerpts cover 17:07–17:13 and 17:27–17:30 UTC. Blank magnetic values denote a missing vector. All summary windows include their start and exclude their end.
