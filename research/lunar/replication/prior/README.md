# Apollo records for 9 August and 1 November 1975

We found no prior A7 identification at the [9 August 14:49:15.5 UTC alignment](../README.md) in the tables below. The main instrument concern is Apollo 14. Its contribution to the [four-station result](../flanks/components.csv) depends on the Y channel, which carried an instrument warning that week.

## 1 November, 00:10:46.25 UTC

We checked the [November alignment](../transfer/neighbors/picks.csv) from 23:40:46.25 on 31 October through 00:39:46.25 on 1 November UTC. The [corrected long-period catalog](https://zenodo.org/records/3560482) brackets it with A345 at 23:08–23:30 and A5 at 03:14–03:40. No A7 entry appears in that interval or in the four S-wave tables described below.

**Two short-period windows overlap.** The [station lists](https://doi.org/10.5281/zenodo.8373651) and [study, §4](https://doi.org/10.1029/2023JE008153) give the following context. The listed bounds can enclose several transients and do not pinpoint their arrivals.

| Apollo | ID | UTC on 1 Nov | Study classification | Overlap |
| --- | --- | --- | --- | --- |
| 14 | 7329 | 00:00–00:15 | Type 0, non-seismic | Alignment and first part of the early window |
| 16 | 4951 | 00:17–00:53 | Type 1, interpreted as thermal | End of early window, entire late and trailing windows |

Apollo 15 has no match using either its calendar dates or its day-of-year fields. The lists omit Apollo 12. None of these windows identifies A7. The glitch and calibration archive has no entry intersecting the check interval. Its two 1 November glitch rows are both later, at 05:26 and 07:11 on Apollo 14 MH2.

**Two channels need scrutiny.** The corrected list flags a dead Apollo 12 vertical channel at 19:01 and 20:56 on 31 October and 03:14 on 1 November. These neighboring entries cannot determine its exact condition at 00:10. The [weekly report, pp. 337–341](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=337) records low instrument temperature and Z motor heating at Apollo 12. No listed downlink outage covers this time. Apollo 14 Y [returned on scale on 30 October](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=334) at −9.96 microradians. The [next report, p. 340](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=340) describes drift off scale high with apparently normal responses sometime between 13:00 GMT on 31 October and 13:00 GMT on 7 November. Its precise status at the alignment is unknown.

## 9 August and the Apollo 14 warning

The [weekly report, PDF p. 263](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=263) covers 13:00 GMT on 8 August through 13:00 GMT on 15 August. It describes the long-period Y sensor as off scale high with apparently normal responses. The preceding report [places Y on scale on 2–6 August](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=256). The next [records its return on 20 August at 22.06 microradians](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=269).

The unit and the slow drift point to the instrument's leveling signal. The weekly warning does not specify the telemetry word. [Apollo 14 telemetry](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html) carries separate Y seismic and tidal outputs. The [ALSEP handbook, table 6-IX](https://www.nasa.gov/wp-content/uploads/static/history/alsj/a16/A16_ALSEP_Sys_Handbook_ALSEP%203_Array%20D_011272.pdf#page=94) gives the Y tidal range as ±24 microradians and [describes its use in leveling](https://www.nasa.gov/wp-content/uploads/static/history/alsj/a16/A16_ALSEP_Sys_Handbook_ALSEP%203_Array%20D_011272.pdf#page=107). The seismic output LPY is today's [MH2](https://doi.org/10.3847/PSJ/ac87af). The [sample audit](../audit.csv) finds no values at either digital limit in the two MH2 windows. That check cannot establish a normal instrument response.

* The [termination report, p. 64, items 10 and 12](https://www.lpi.usra.edu/lunar/ALSEP/pdf/NASA%20RP-1036.pdf#page=64) ties the leveling problem to loss of command capability and estimates roughly nine usable days as Y moved between extremes. Yet a [31 August event](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=283) was observable even with both axes off scale low.
* [The same high warning](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=289) covered the known A7 on 6 September. Both that event and the 13:04 A1 on 9 August have LPY as the only Apollo 14 channel marked visible in the [expanded catalog extract](../../events.csv). Neither verifies the candidate.
* The [other station reports, pp. 261–264](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=261) record Apollo 16's filter returning to its intended setting on 8 August and Apollo 12's Z drive motor running for warmth with its temperature reading off scale low. The three-station decision survives removing Apollo 12's vertical component. The week's reports identify no significant seismic event during monitoring. Real-time support was intermittent.

## Shared tables and August checks

The [corrected 2018 long-period list](https://zenodo.org/records/3560482) has 13,058 rows and exactly the same 13,057 distinct start times as the expanded catalog. The duplicate time is 1976-310-1414. On 9 August the A1 entry ends at 13:40 and the next entry spans 15:29–15:35 with a tentative remark about an impact near station 15. Neither interval overlaps the match.

The [four supplemental S-wave tables, archive 11](https://zenodo.org/records/16809589) contain 397 rows including repeated observations under different criteria. Their sole day 221 entry for 1975 is the 13:04 A1. They start from known event times, so they cannot rule out a missing event. Both low-frequency tables give Apollo 14 A7 delays of −79.1 and −14.8 seconds for 1976-211 and 1977-035 relative to 1976-184. The [training delays](../alignment.csv) agree within 0.2 seconds.

The [glitch and calibration archive](https://doi.org/10.5281/zenodo.15715187) has no listed glitch interval or calibration command on 9 August. The nearest listed dates on each side show why an empty day is weak evidence. The [glitch study](https://doi.org/10.1029/2025JE009277) also reports fewer detections during lunar night.

| Apollo | Glitch starts before / after | Calibration commands before / after |
| --- | --- | --- |
| 12 | 6 / 16 Aug | 8 / 11 Aug |
| 14 | 6 / 16 Aug | 18 Jul / 20 Aug |
| 15 | 3 / 11 Aug | 8 / 10 Aug |
| 16 | 8 / 11 Aug | 8 / 11 Aug |

Run `python3.12 -I run.py --fetch` once for the three checked supplements (about 111 MB) and the [short-period tables](../catalog.py) if missing. Then `python3.12 -I run.py` reproduces the table comparisons offline. The mission reports were reviewed manually. This check cannot establish priority over unpublished or unexamined lists.
