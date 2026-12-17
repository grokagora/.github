# Shared gaps in the Apollo short-period catalog

In 44 cases the published search windows at Apollo 15 and 16 both start within three minutes of the Apollo 14 window on the same UTC date. **42 contain a gap of at least five consecutive seconds in all three stations' time tags.** In 30 the shared gap lasts at least three minutes.

One exact match starts at 22:52 on February 14, 1977. The three stations lack time tags for 1,080 consecutive seconds from 23:14:59. An [operations report from that week](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=46) records an 18-minute loss for all stations from 23:15 to 23:33 because another task had priority. A [June 1976 report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1976.pdf#page=241) also identifies a higher-priority task during the gap that starts at 12:59:54 on June 27.

The [catalog study](https://doi.org/10.1029/2023JE008153) describes sliding detection windows, interpolation over gaps and classification using the signals inside each window. A start time is a window boundary. Seismic arrivals can fall elsewhere, and real signals can share a window with missing data. At least one of Apollo 14 and 16 already carries Type 0, the non-event class, in 41 of the 44 matches. Both do in 34. These counts do not establish that the gaps triggered the detector or that any entry needs reclassification.

The [published files](https://doi.org/10.5281/zenodo.8373651) also disagree internally. Every Apollo 15 match here has a Start date different from the year and day-of-year fields. Replacing just its date with those fields leaves seven triples. The [proposed crosswalk](../README.md) retains the original timestamps and assigns Type 0 to 25 of the 44 Apollo 15 windows, with four unresolved.

## Reproduction

Run `python3.12 check.py --check` from this folder. It reads the parent calendar files, retrieves about 9 MB of [EarthScope XA miniSEED](https://service.iris.edu/fdsnws/dataselect/1/) using curl, verifies [SHA-256 hashes](inputs.csv) and compares both output tables byte for byte. Use `--calendar` or `--cache` for alternative input directories. Omit `--check` to rebuild the tables.

[Triples](triples.csv) retain the published IDs, classes, timestamps and durations in minutes. The match includes both three-minute endpoints. [Gaps](gaps.csv) uses the intersection from the latest Start through, but excluding, the earliest End. Each one-second UTC bin is empty at a site if no positive ATT receiving timestamp falls in it. The longest shared gap counts consecutive bins empty at every site. A run touching a window boundary may extend beyond it. This measures timing coverage only. No waveform values are interpolated or tested here.
