# What did the instruments record when the astronauts left?

We checked the [three lunar module ascent times](https://www.nasa.gov/wp-content/uploads/static/history/SP-4029/Apollo_18-29_LM_Lunar_Impact.htm) on the [second daily tapes](ignitions.csv). The [planned comparison](plan.md) covers three thermal readings and three light readings per station. The lunar modules took off at different distances from differently oriented stations. This tests for a shared signature.

| Apollo | UTC | AX4 | AX5 | AX6 | AX2 plate |
| --- | --- | ---: | ---: | ---: | ---: |
| 12 | 1969-11-20 14:25:47 | 0 | +4 | 0 | −0.5 |
| 14 | 1971-02-06 18:48:42 | +1 | +1.5 | 0 | −1 |
| 15 | 1971-08-02 17:11:23 | 0 | 0 | 0 | −1 |

Each number is the median raw count in the next five minutes minus that in the previous five minutes. Apollo 12's file begins about 4 minutes 25 seconds before ignition, so the first contrast is partial and the longer one is unavailable. AX1 and AX3 held steady by this statistic at all three sites. No solar channel recorded a qualifying near-dark reading in the available ±60 minutes. The [full sample table](departures.csv) shows rejected frames and command receipts, including no accepted detector power changes 027 or 031.

AX5 changed most at Apollo 12 and 14. Respectively 5 of 43 and 3 of 81 [usable one-minute shifts](contrasts.csv) gave at least as large an absolute change, including the actual time. These windows overlap. A passing cloud could be missed between samples. These tests do not establish dust removal or a universal optical response.

## The magnetometer did register the departure

The [published ascent plot, figure 11-20](https://www.lpi.usra.edu/lunar/documents/NASA%20SP%20315.pdf#page=294) attributes a magnetic disturbance to exhaust plasma. We compared the [430.9-second burn](https://ntrs.nasa.gov/api/citations/19730018074/downloads/19730018074.pdf#page=8) starting at 17:11:23.2 UTC with adjacent periods of the same length and the rest of the day. The vertical component is X.

| Interval | Valid | Missing | Median magnitude | Vertical standard deviation |
| --- | ---: | ---: | ---: | ---: |
| Before | 1,427 | 0 | 13.45 nT | 2.28 nT |
| During | 1,257 | 171 | 23.55 nT | 17.05 nT |
| After | 1,391 | 36 | 12.22 nT | 4.86 nT |

Even putting all 171 missing burn magnitudes at zero leaves a median of 21.50 nT. The largest vertical standard deviation in 8,453 overlapping comparisons entirely outside the burn was 7.00 nT. The scan starts every ten seconds relative to ignition and requires at least 80% of expected vectors. Its maximum including the burn occurs in a window starting 20 seconds after ignition. The [replay](ignition.py) checks a known finding under another comparison. We chose the statistic after examining the signal.
