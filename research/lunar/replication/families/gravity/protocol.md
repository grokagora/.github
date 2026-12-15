# Independent prediction for the Apollo 17 gravimeter

Freeze before downloading Apollo 17 data or calculating further waveform results. The [four-station result](../followup.csv) is known. Its 1977-147 anchor is 18:12:47 UTC, 30 minutes 13 seconds before an unclassified Apollo 12 entry. This date was selected on the other four stations. A repeat near the A22 source should also resemble A22 at station 17. A [published survey](https://doi.org/10.1002/2014JE004724) recovered 12 of 13 known A22 events by inspecting gravimeter data. A previously unseen weak event might be harder to identify.

## Training and clock

Use the [JAXA work tapes](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data). Use these eight known A22 entries as a fixed template and leave-one-out calibration pool. The first is a known strong match on S15 and S16. Include any others listed below that meet the waveform checks. Exclude all other entries from training.

| Catalog start | WTN file |
| --- | --- |
| 1976-101-1830 | 2.31 |
| 1976-156-2332 | 4.17 |
| 1977-118-1204 | 15.11 |
| 1977-146-1403 | 16.19 |
| 1977-174-0333 | 17.25 |
| 1977-200-1041 | 18.31 |
| 1977-226-1500 | 19.34 |
| 1977-253-2022 | 21.34 |
| 1977-147 target and comparison | 16.21 |

Align known events against the same 1975-249-1744 reference at S15 and S16 using the [family method](../protocol.md). Require both early and late joint correlations at least 0.06 after sign correction. Apply that sign to the raw gravimeter signal at the catalog time **minus** the matching reference lag. Do not select or align templates on station 17. Lock the resulting list before checking the target tape.

Read the continuous gravimeter words in tracking time (35-bit time from the first day of the year, accounting for the day convention). Use the 31 measured samples per normal frame at 53 Hz and interpolate the missing first slot. Bandpass from 1.4 to 1.8 Hz following the published survey. Resample to 16 Hz for scoring. Mask gaps over two seconds, excluding at least five seconds either side and at file edges. Reject flat segments. Use a zero-phase fourth-order Butterworth filter, clipping filtered values at six robust standard deviations from zero. Keep the 0–600 s interval at the aligned time, giving earlier arrivals at nearby station 17 a chance to register.

## Decision

* Normalize each waveform after mean removal. Take an equal-weight signed stack of usable known A22 records. Require three or more independent training events and at least two successful leave-one-out tests, each evaluated with at least two other usable templates. Keep the 1977-147 data out of all training and calibration.
* Use the largest **signed** correlation within ±0.25 s of the fixed time. Compare against identically scored whole-second shifts preserving the fractional time in the same tape. Exclude shifts within 1,200 s and require at least 10,000 valid shifts. Report (1 + shifts scoring at least as high)/(1 + valid shifts). For calibration, require a fraction at most 0.01 for each success. No retuning after seeing calibration results.
* Test 18:12:47 with positive sign. For the 18:43 catalog alternative, allow either sign within ±120 seconds of the listed start, with the same maximization at each control shift. Require a fraction at most 0.005 each. A positive result requires the calibration condition too. Treat a gap or inadequate coverage as inconclusive. An unsuccessful 18:43 match cannot exclude a different source or a transcription error.
* As diagnostics, report 1.4–1.8 Hz energy at each aligned time relative to equal-length windows elsewhere on the same tape, and inspect signal strength and timing near both proposed events at S12, S14, S15 and S16. Compare 1977-146 and 1977-147 for duplicated data, particularly the absolute timestamps and raw counts. Check published catalog and hardware records. These checks cannot rescue a failed gravimeter test.

The gravimeter is a different sensor on the same telemetry network. Repeated waveforms help test a source interpretation. They cannot establish a unique fault, precise location, origin time or catalog priority.
