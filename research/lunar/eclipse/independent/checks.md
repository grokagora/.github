# What did the Apollo hardware record?

**Two instruments each ranked the May 25, 1975 eclipse first in a 90-day search.** Both Apollo 15 probes timed the return of sunlight within ten minutes. Apollo 12 missed that limit. The sunshield delay and solar-cell duration tests also failed.

## Finding an eclipse day

A [2015 restoration](https://www.hou.usra.edu/meetings/leag2015/pdf/2019.pdf) already plotted Apollo 15 probe 1 for this period. We knew the eclipse date when fixing the [thermal plan](thermal-plan.md). The daily search received no eclipse time.

We scaled each index to one at the May 10 night median and zero at the May 22 day median. Every ten minutes we compared the central 40 minutes with **both** windows three to five hours away. A positive contrast indicates a shift toward night relative to both. We used the weaker of the two Apollo 15 contrasts.

| Instrument and dates in 1975 | Eligible grids | May 25 peak UTC | Contrast | Best other day |
| --- | ---: | --- | ---: | ---: |
| [Apollo 15 heat flow, Apr 2–Jun 30](hfe-days.csv) | 12,575 | 07:00 | 0.725196 | 0.000821 |
| [Apollo 12 solar wind, Apr 3–Jul 1](sws-daily.csv) | 12,826 | 06:50 | 0.661017 | 0.016949 |

All 90 dates qualified in each search. Both winners were unique, exceeded 0.3 and fell within 90 minutes of predicted sunlight return. The equipment readings cannot establish ground temperature.

## Timing the strongest night signal

We timed the midpoint of the first and last unsmoothed maxima within four hours of 05:50 UTC. Errors are observed minus predicted. The comparison time is 06:58:01 UTC, 70 minutes after global maximum.

| [Local exit](../geometry/contacts.csv) UTC | Index maximum UTC | Error in seconds | Error vs comparison in seconds |
| --- | --- | ---: | ---: |
| [Apollo 15 probe 1](hfe-timing.csv) 06:55:53 | 06:51:07.582 | −285.418 | −413.418 |
| [Apollo 15 probe 2](hfe-timing.csv) 06:55:53 | 06:59:16.612 | +203.612 | +75.612 |
| [Apollo 12 cup](sws-timing.csv) 06:51:10 | 07:06:22.0085 | +912.0085 | +501.0085 |

Apollo 15's two predictions **tie** at 244.515 seconds mean absolute error. Each [probe](hfe-window.csv) has 66 readings about 435 seconds apart. [Apollo 17 lacks coverage](hfe-coverage.csv) across the shadow. This single eligible station-date cannot satisfy the [earlier three-date requirement](../heat-test.md). The [cup record](sws-window.csv) has 513 readings with 21 tied maxima from 06:57:00 to 07:15:43. Its midpoint missed the ten-minute limit.

* For the [raw heat-flow data](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15hfe_raw_arcsav/data/), the [Apollo 15 handbook](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=167) identifies the differential pairs DH14/DH34 and DH16/DH36. The [night and day controls](hfe-controls.csv) have 193–198 observations each. [Neither 13-bit endpoint](hfe-ranges.csv) appears in the eclipse window. Across the whole record, one unflagged zero and seven steps of at least half the digital range in under eight minutes remain in the analysis. Counts alone cannot prove monotone calibration.
* [NASA identifies DW-14](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a12sws_raw_arcsav/data/a12_sws_1975145_l1_arcsav_w.xml) as the cup assembly temperature sensor. The [90 files](sws-sources.csv) yielded 136,535 valid readings spanning 96–167 counts. Night and day medians were 98 and 157 from 1,509 and 1,522 readings. Both instruments exceeded 30 readings per control day. We excluded flagged and missing data and added subrecord offsets to Earth reception times.

## Crossing from Apollo 14 to 16

The [sunshield plan](shield-plan.md) required a pooled delay of +10 to +20 minutes and four individual delays in that range. **None qualified.** Mean [correlation](shield-correlations.csv) peaked at +23 minutes (0.99834517), versus 0.98721166 at the [seismic delay](../pair-results.md) of +15. AT1 and AT2 separately peaked at +23. All ten drops exceeded 20 counts.

| Eclipse | [Sunshield delay](shield-peaks.csv), min | [Geometry](../transit-times.csv), min | Count drops at 14 and 16 | [Apollo 14 dark minutes](shield-light.csv) |
| --- | ---: | ---: | --- | ---: |
| 1972-07-26 | 26 | 17.48 | 96.5 / 68.5 | 102 |
| 1974-06-04 | 23 | 18.05 | 99 / 79.75 | 136 |
| 1974-11-29 | 23 | 16.23 | 110.75 / 88.5 | 172 |
| 1975-05-25 | 21 | 16.98 | 108.75 / 94 | 178 |
| 1975-11-18 | 22 | 17.28 | 113.75 / 88.25 | 165 |

Geometry averages the entry and exit delays at 50% coverage. Mean absolute differences were 5.80 minutes against geometry and 8.00 against +15. The five preceding non-eclipse full moons had pooled drops of at most 0.5 counts and a best mean correlation of −0.222336 at +32 minutes. The AE8 voltage comparison peaked at −15 minutes during eclipses. No control had a usable voltage correlation.

The Apollo 14 cells fell to 10% of daytime output or less for at least 30 minutes on all five targets and no controls. Only **two of five** met both 15-minute edge tolerances. Four were required. Neither hardware test identifies what caused the vibrations.

## Reproduce

Run here with Python 3.12 and curl. The [34 tapes](shield-tapes.csv) from [JAXA](https://data.darts.isas.jaxa.jp/pub/apollo/pse/) carry [housekeeping word 33](https://darts.isas.jaxa.jp/missions/apollo/format/PSE_Tape_Format.html). The [channel table](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=102) and [Apollo 16 drawing](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%2327%20-%20ALSEP%20Sys%20Handbook_ALSEP%203_Array%20D_011272.pdf#page=25) identify the sensors. The decoder checks tape digests and rejects flagged clocks, tape and bit errors, slow frames, bad sync, invalid counts and duplicates. It compares 70,456 readings with the [extract](shield-raw.csv.gz).

~~~sh
python3.12 -IB shield_raw.py --check
python3.12 -BS shield.py --check
python3.12 -IB verify_optical.py

mkdir -p .raw/hfe
for site in 15 17
do
  file="a${site}_hfe_1975_l1_arcsav_1.tab"
  curl -fsSL --retry 3 "https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a${site}hfe_raw_arcsav/data/$file" -o ".raw/hfe/$file"
done
python3.12 -IB hfe_raw.py --cache .raw/hfe --check
python3.12 -BS sws.py --cache .raw/sws --check
python3.12 -IB verify_heat.py --hfe .raw/hfe --sws .raw/sws
~~~

The [thermal verifier](verify_heat.py) independently locates channel names and uses ten-minute bins and exact ratios. The [housekeeping verifier](verify_optical.py) runs offline on the two compressed extracts.
