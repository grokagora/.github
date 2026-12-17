# Apollo catalog windows during lunar eclipses

The Apollo 14, 15 and 16 short-period catalog contains **25 window starts during six total lunar eclipses**. We counted **nine starts** in the corresponding intervals on nearby full moons, with about 3.7 times as much observing time. Twelve of 14 eclipse intervals at individual stations had at least one start, compared with eight of 52 control intervals.

A catalog window can contain several signals, include instrument noise or overlap another window. A start marks the edge of a selected interval. It need not mark the onset of a quake. This comparison motivated the separate [waveform test](../protocol.md). We knew the eclipse dates and these counts before planning that test.

## What was already known

The [ALSEP termination report](https://www.nasa.gov/wp-content/uploads/static/history/alsj/19790014808_1979014808.pdf#page=86) documents an Apollo 17 listening period during the 25 May 1975 eclipse. The [original analysis, Appendix A, Figure 6](https://ntrs.nasa.gov/api/citations/19760026027/downloads/19760026027.pdf) reported about 25 thermal moonquakes **per hour** during cooling, followed by mostly smaller events during reheating. The authors call it a solar eclipse from the lunar surface. That rate and our count of 25 **windows across six eclipses** measure different things.

A [2025 study of Apollo instrument glitches](https://doi.org/10.1029/2025JE009277) also linked glitches with eclipses. Our question is whether published short-period windows at three other sites concentrate during eclipses compared with the same phase of nearby lunations. We make no priority claim. Local hardware, lunar material and observing practices could all contribute.

## Matched full moons

Use the [NASA full moons in UT](https://eclipse.gsfc.nasa.gov/phase/phases1901.html) to the minute. The [NASA eclipse table](https://eclipse.gsfc.nasa.gov/LEdecade/LEdecade1971.html) gives maxima in dynamical time. We transcribed **UT** contacts and maxima from the individual maps linked in [moons.csv](../moons.csv), rounding maxima to the nearest second. The two magnitude columns give the fractions of the lunar diameter immersed in the penumbra and umbra at maximum. Negative umbral magnitude indicates a miss. The maps describe the Moon as a whole. Individual landing sites enter and leave shadow at different times.

For each total eclipse and station, include the two preceding and two following full moons if they were outside eclipse and inside the station's catalog span. The first and last timed entries define that span. Apollo 14 in February 1971 and Apollo 15 in August 1971 each lack the two earlier controls. For each control, shift all eclipse contacts by the difference in almanac full-moon times. This preserves the duration and position of each interval relative to full moon. It does not fix the exact local Sun angle, libration or instrument state.

Count each Start timestamp from the first contact inclusive to the last exclusive. Ignore the Type and separate day fields, given the [Apollo 15 date discrepancy](../../replication/five/calendar/README.md). [Matches](matches.csv) gives each station, lunation offset, contact times, counts and original row numbers for the broadest interval. Offset zero marks an eclipse. All other contact times are shifted comparison boundaries. We compare UT directly with the catalog’s minute-resolution UTC times. No window start falls within 12 minutes of a P1 or P4 boundary across the 66 intervals. One U4 comparison boundary lies just 56 seconds after a start, so the narrower count is sensitive to rounding.

| Interval | Eclipse starts | Control starts | Eclipse station-hours | Control station-hours |
| --- | ---: | ---: | ---: | ---: |
| Any shadow, P1–P4 | 25 | 9 | 79.47 | 294.64 |
| At least partly in umbra, U1–U4 | 15 | 8 | 49.37 | 182.80 |
| Entire Moon in umbra, U2–U3 | 6 | 1 | 16.05 | 58.16 |

These intervals are nested. The broad interval gives 10.30 times as many starts per scheduled station-hour. Excluding Apollo 15 leaves 13 starts across nine eclipse intervals and five in 34 control intervals.

| Eclipse | Stations | P1–P4 starts | Highest count on a matched full moon |
| --- | --- | ---: | ---: |
| 10 Feb 1971 | 14 | 0 | 0 |
| 6 Aug 1971 | 14, 15 | 3 | 1 |
| 30 Jan 1972 | 14, 15 | 5 | 0 |
| 29 Nov 1974 | 14, 15, 16 | 6 | 1 |
| 25 May 1975 | 14, 15, 16 | 6 | 3 |
| 18 Nov 1975 | 14, 15, 16 | 5 | 1 |

For the last column we compare only full moons with the same set of stations as the eclipse. The first date ties at zero. All five later eclipses exceed each nearby comparison. Stations share an eclipse and windows can overlap, so the six dates are the natural units for interpreting the result.

## Checks and limitations

[Coverage](coverage.csv) gives nominal and observed clock seconds for each interval using 74 [NASA PDS ATT files and their SHA-256 digests](sources.csv). We drop missing timestamps, sort those inside the interval and sum successive differences capped at 0.604 s, approximately one clock sample. This avoids counting gaps as continuous telemetry. The clock can be present when short-period samples are unusable. It cannot establish that the catalog was searched uniformly.

The clock covers 78.40 eclipse station-hours and 292.14 control station-hours within P1–P4. Dividing the counts by those exposure estimates gives a rate ratio of 10.35. Restricting to intervals with at least 90% clock coverage leaves 24 starts in 13 eclipse intervals and six in 50 controls.

The comparison depends on lunar phase. In a further [time-shift check](shifts.csv), moving the same P1–P4 intervals by −2, −1, +1 and +2 Earth days gave 25, 7, 10 and 7 starts, respectively, before any coverage filter. **Two days earlier gave just as many starts as the eclipses.** The excess is relative to nearby full moons. It does not imply record activity across the lunar day.

## Reproduction

Run from this directory with Python 3.12. The offline check recomputes the window counts and verifies the archived clock table by hash.

~~~sh
python3.12 -IB check.py
~~~

To rebuild the tables, run the commands below. The telemetry replay uses curl to fetch NASA ATT files. To use previously downloaded files, pass their directory to `telemetry.py` with the `--cache` option.

~~~sh
python3.12 -IB compare.py
python3.12 -IB telemetry.py
python3.12 -IB check.py
~~~

Window times and row IDs come from the [High frequency moonquake catalog, v1.0.0, with author credits](https://doi.org/10.5281/zenodo.8373651) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [archived source files](../../replication/five/calendar/) decompress to the original bytes. The sample selection, matched intervals and counts are our own.
