# The April 1977 eclipse at Apollo 17

All four Apollo 17 geophones recorded their strongest increase among six usable full moons on April 4, 1977. The [predicted shadow](lspe-plan.md) covered 91.2% of the Sun at this site. The November 6, 1976 eclipse covered 36.0% and ranked second. These were the only eclipses among the eight dates in the [Caltech archive](https://data.caltech.edu/records/d7mk4-f8t44). Two other dates lacked coverage.

## What passed

* **Event count failed.** Six distinct [Grade A events](lspe-counts.csv) fell in the four hours around the April full moon. December 6 and the control two days after the February full moon also had six. The plan required a unique maximum across 40 windows. November had three. The [published catalog](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2022JE007704) counts discrete detections across all four geophones. A zero can reflect missing observations.
* **Waveform contrast passed among eligible dates.** In each ten-second block we measured the root mean square of differences between successive voltage samples. We took the log of each five-minute median and compared the central four hours with the outer six hours pooled. The [median contrast](lspe-wave.csv) across geophones was +0.646 in April and +0.273 in November, equivalent to factors of 1.91 and 1.31. All [four contrasts](lspe-wave-geo.csv) were positive on both dates. The separate [two-rise rule](../shortlist.md) gave April a negative score and third place.
* **Timing passed.** Each geophone best matched the [Apollo 15 profile](../transit-input.csv.gz) ten minutes later. Across [25 tested shifts](lspe-wave-shifts.csv), the median correlation peaked at 0.809. It was 0.799 at +15 minutes and 0.727 at zero. All 72 bins were available at every shift. The geometric maxima at the two sites were 12 minutes 12 seconds apart. The nearby scores leave the exact delay uncertain.

## Coverage and operations

The corrected hourly archive contains miniSEED records despite its SAC filename. We checked the [headers](lspe-wave-hours.csv.gz), rounded each UTC block boundary to the nearest sample, and skipped short and constant blocks. April and November each lost two blocks per geophone around midnight. Every [five-minute bin](lspe-wave-bins.csv.gz) on both dates retained at least 15 blocks.

We checked the [original tape timestamps](https://darts.isas.jaxa.jp/missions/apollo/format/Work_H_Format.html) across receiving stations. Restricting to locked frames without software clock flags, the [longest intervals](lspe-wave-gaps.csv) in twelve hours were 0.170 seconds in April and 2.118 seconds in November. Gaps of 388 and 226 minutes left January and March with 0 and 4 usable central bins out of 48.

The [November report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1976.pdf#page=412) and [April report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=86) confirm high-rate listening with occasional mode changes. The [April loss log](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=89) lists a 20-minute interruption on April 3 during the outer comparison period. The combined tape timestamps span it. The station also attempted to recenter a separate gravimeter on April 4 at an unspecified time. Timestamps alone cannot certify signal quality. Four sensors share one site, and the timing agreement cannot distinguish ground motion from equipment responding to temperature.

## Replay

Run from this directory with Python 3.12, NumPy 2.5.5 and ObsPy 1.5.2. The first command uses the published bins offline. The remaining checks download about 505 MB, including [Caltech byte ranges](lspe-wave-ranges.csv) and [JAXA work tapes](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data).

```sh
python3 lspe_wave.py --check
mkdir -p .raw
curl -fsSL https://data.caltech.edu/api/records/d7mk4-f8t44/files/GradeA_thermal_mq_catalog_final.csv/content -o .raw/grade-a.csv
python3 lspe_catalog.py .raw/grade-a.csv --check
python3 lspe_wave.py --cache .raw --check
python3 lspe_gaps.py --cache .raw --check
```
