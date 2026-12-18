# A four-week check on the magnetic gap

The pilot [said he was approaching the magnetometer](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473431). Twenty-five seconds later, the magnetic record stopped for 32 seconds. **We ranked 232 gaps longer than three seconds by the weaker of the readings on either side. The gap during the pilot’s approach ranked first.** One edge reached 41.70 nanoteslas and the other 50.53. The [station kept transmitting](continuity.md).

The [test plan](long-test.md) used the known event to set the threshold of 40 nT on both sides before decoding the next nine tapes. Two other gaps came within one nanotesla of meeting it. They followed the lunar module’s liftoff. [The instrument team](https://www.lpi.usra.edu/lunar/documents/NASA%20SP%20315.pdf#page=294) had already reported a magnetic disturbance during ascent and attributed it to exhaust plasma. Its figure covers half an hour. It does not identify the cause of either gap.

| Highest weaker edges, August 1971 UTC | Gap in seconds | Before, nT | After, nT | Good station frames |
| --- | ---: | ---: | ---: | ---: |
| 1 Aug 17:08:56 | 32.30 | 41.70 | 50.53 | 53 |
| 2 Aug 17:15:18 | 3.32 | 57.94 | 39.40 | 5 |
| 2 Aug 17:14:01 | 3.32 | 44.36 | 39.10 | 5 |
| 10 Aug 00:57:46 | 3.32 | 57.51 | 32.49 | 5 |
| 10 Aug 01:12:31 | 5.74 | 31.91 | 40.53 | 9 |

The 50.53 nT reading was the daily maximum on August 1. [Other days](daily.csv) reached much higher values. [The field record](field.md) and the [mission report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=141) together favor a nearby life-support backpack during the approach. The report gives no time. The instrument cannot tell us what later covered the cells at the central station.

## What the controls changed

* **Preserved transmissions are common.** Among 7,861,624 valid readings over August 1–28 we found [232 interruptions](month.csv). On August 1–2, 3 of 15 retained at least 90% of expected station frames. On August 3–28, 67 of 217 did. These 70 include nine file boundaries and three missing physical blocks. The remaining 58 are internal to intact data. Fourteen other gaps lack adequate station coverage on one or both flanks.
* **A reversal is not unique.** Among the 70, 44 have measurable changes in both edge windows. Fifteen reverse along the same dominant component, including the visit. The [July 31 calibration and boom layout](offset_check.md) point to the east-facing sensor for the visit. Its axis accounts for 99.2% and 95.5% of the squared step coefficients. The direction of a magnetic field does not locate its source.
* **Scheduled calibration is unlikely.** The [station timer and mission logs](flip_clock.md) put the first two calibrations many hours away from the visit. The first automatic calibration was on August 10. The instrument accepted a range command 5.434 seconds after the August 1 gap ended. The [archive documentation](https://pds-geosciences.wustl.edu/Lunar/urn-nasa-pds-apollodoc/document_common/apollo_scientific_experiments_data_handbook.pdf#page=140) defines the missing value without a reason code. Saturation is unproven.

## Replay

Run `uv run --python 3.12 --with numpy==2.5.5 python -B month.py --check` from this folder. The [decoder](month.py) verifies [ten NASA files](magnetic.sha256) from [SPDF](https://spdf.gsfc.nasa.gov/pub/data/apollo/apollo15_alsep/lunar_surface_magnetometer_lsm/0.3-sec_magnetic_vectors/) and [29 station files](august.csv) from [JAXA](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data).

[Volume checks](volumes.csv) show missing physical block numbers. Hold their positions and drop all four affected logical records. Each volume starts in a partial record and ends with padding in the last data row followed by a filler record. Exclude these and triple 999.9, sort valid times within each volume to handle subsecond reversals, then compare adjacent readings across volume boundaries. File and block gaps cannot be attributed to the instrument. Daily totals count recorded vectors, including closely spaced times. The first day reproduces [the original count and peak](continuity.md).

Require a clean station frame within five seconds on each side for the bounded flag. All 70 preserved gaps pass. The denominator for preservation is half the number of missing vectors inferred from 0.30187 s spacing. Count good frames inside the gap with a 20 ms margin. Report [magnetic command receipts](continuity.py) from two minutes before to two minutes after. For each edge take seven consecutive intervals, checking each to 20 ms, and project the net change onto the [three August 1 directions](basis.csv) without rounding the coefficients. Report the dominant signed component and its share of squared coefficients. Exclude missing intervals and zero net changes from reversal counts. The comparisons are descriptive and the gaps cluster in time.
