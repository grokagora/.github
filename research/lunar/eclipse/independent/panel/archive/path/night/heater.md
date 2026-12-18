# The night Apollo 15 lost automatic heating

A stray command explains the one lunar midnight when the seismometer thermometer read zero. **The annual pattern survives without that night.** Across 76 lunar midnights the correlation of log short-period fluctuation with the February curve is .615. Across the other 75 it is .609.

![Hourly thermometer and vibration readings with a comparison against 55 other lunar nights](shutdown.svg)

The [September 20, 1974 operations report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1974.pdf#page=264) records that the Guam station observed a spurious command at 21:43 GMT on September 13. It switched the Apollo 15 seismometer’s automatic thermal control off. Mission control restored it at 13:51 on September 16. The same report records all three long-period axes against their limits on September 16 and releveling of the X axis on September 18. Comparisons with those channels should flag this interval.

## What the tapes show

The [command archive](calibration.md#replay) has one accepted thermal command at 21:43:33 UTC on September 13 and three between 13:51:18 and 13:51:58 on September 16. The [raw mode and temperature observations](heater_times.csv) agree with the historical account.

| UTC in 1974 | Automatic control | Temperature code |
| --- | --- | ---: |
| Sep 13, 21:43 | Last on reading before shutdown | 527 |
| Sep 13, 21:44 | First off reading | 519 |
| Sep 14, 01:53 | Off | 0 |
| Sep 16, 13:52 | First on reading after restoration | 0 |
| Sep 18, 11:58 | On | 1 |
| Sep 20, 16:28 | On | 500 |

These times mark the thermal mode sample in each roughly 54-second scan. The temperature is the scan median. Zero denotes the bottom of the readout range. The first zero appeared about four hours after shutdown. Across 6,863 consecutive retained scans the median stayed at zero. The first positive reading appeared about 46 hours after the switch back to automatic mode. Gaps between scans limit timing. The actual minimum temperature is unknown.

## What did the short-period instrument do?

Six-hour median fluctuations fell 1.2% across shutdown and rose 1.2% across restoration. The [other window lengths](heater_edges.csv) show why this is weak evidence for a heater effect. The first hour after shutdown was 12.4% higher, while the 12-hour comparison changed by only +0.1%. The 24-hour comparisons fell about 5–6% across **both** switches. Local solar time, changes in background activity and delayed thermal recovery confound longer comparisons. One accident cannot establish the sensitivity of the instrument to ordinary temperature changes.

The [76 midnight windows](heater.csv) contain 25,669 retained scans in automatic-on mode and 327 in automatic-off mode. All 327 were on September 16, 1974. The other unusual temperature median, 303 on August 20, 1971, occurred with automatic control enabled. Excluding both unusual nights and removing a linear dependence on temperature from both variables leaves a [correlation](heater_scores.csv) of .603 in the XA archive and .512 in the direct tape analysis. Both derive from the same transmissions. The mode indicator cannot tell us the heater duty cycle.

## How much of the fall was normal?

We compared the same hours relative to lunar midnight on [55 other nights](recovery.csv). In the archive's half-hour data, typical fluctuations fell 19.9% from the preceding 64 hours to the shutdown interval, then another 14.6% over the next 64 hours. On the other nights the median changes were −16.8% and −15.3%. Much of the decline is typical of this part of the lunar night.

During the outage, the reading was 3.2% below the geometric mean of the two neighboring periods. Five of the other 55 nights dipped further. Their median dip was 0.5%. Using 24 hours after each command as the middle interval gives the fourth deepest dip of 55 at shutdown and 22nd of 52 at restoration. The thermometer stayed at zero through most of the final 64 hours. They cannot serve as a fully recovered baseline.

The upper plots use [hourly medians](heater_hours.csv) from the tapes. The lower plot uses the earlier [half-hour archive](README.md#the-search-that-led-here), which has different processing and a longer baseline. Align the first command in each group to the nearest-hour estimate of lunar midnight, then place those same offsets on other nights. Take the median log fluctuation in each of three equal consecutive spans with at least half the possible complete half-hours. Include samples by half-hour midpoint and omit eclipse dates and adjacent dates. These are exploratory checks. No other night gives an identical set of operating conditions.

## Replay

[The instrument manual](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=378) places AL-6 in frame 39 of word 33 and DL-07 in word 37 of odd frames. Use the same [complete scans and receiver overlap filters](receivers.md#methods-and-replay) as the tracking check. Keep all those scans for housekeeping. For short-period fluctuations also omit scans with any adjacent jump above eight counts. Compare periods on either side of each command group excluding one minute at each edge. Use reception times. For the [hourly series](heater_hours.csv) and event tables, process each UTC tape separately and discard scans crossing tape boundaries.

Run after the [gain audit](gain.md#reproduction) and [command supplement setup](calibration.md#replay). The script retrieves missing [daily files](heater_tapes.csv) for September 11–21 from [JAXA](https://data.darts.isas.jaxa.jp/pub/apollo/pse/) and verifies the inventory MD5 digests. Pass `--cache DIR` to use one telemetry directory or `--event-cache DIR` for the September files separately.

```sh
uv run --python 3.12 --with numpy==2.5.5 python -B heater.py --check
uv run --python 3.12 --with numpy==2.5.5 python -B recovery.py --check
python3.12 -IBS shutdown.py
```
