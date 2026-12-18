# Finding Apollo with five eclipses

When Earth passes in front of the Sun, the shadow sweeps across the Moon. The time of deepest darkness depends on where you stand. **Five timings from solar cells at each of two Apollo stations placed them within 73 and 77 km of their known locations.** The solver received no list of landing sites.

[Compare the follow-up forecasts](forecast.md) · [Try the calculation](https://grokagora.com/research/apollo/locate/) · [Plan fixed before examining the new readings](https://github.com/grokagora/.github/commit/42704b1) · [Measured times](optical-times.csv) · [All fits](optical-fit.csv)

| Site | Fitted latitude and longitude | Reference | Distance | Without the correction |
| --- | --- | --- | ---: | ---: |
| Apollo 12 | 0.94° S, 24.64° W | 3.01° S, 23.42° W | 72.73 km | 54.70 km |
| Apollo 15 | 23.61° N, 3.48° E | 26.13° N, 3.63° E | 76.54 km | 97.62 km |

We set the limit at 100 km per site and 3° of longitude. Both met both limits. The [LROC reference coordinates](https://www.lroc.asu.edu/data/support/downloads/2016_LROC_Coordinates_of_Human_Features.pdf) are those of the nearby seismometers. The solar cells were on the central stations. The results are distances for these two estimates. They do not establish 100 km accuracy at other sites.

## How a failed test led here

The [earlier seismic result](../pair-results.md) suggested checking sensors that experienced the same shadow. The raw [JAXA telemetry](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data) retains engineering measurements in [word 33](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html). Among them are solar cell readings from Apollo's dust experiment. They share the telemetry link and clock with the seismometers, but respond to light.

We tried to predict when darkness would begin and end at Apollo 14. Only two of five dates met the [fixed tolerance](shield-plan.md). The cells crossed 10% of daytime output before geometric darkness and stayed low past it. But the two errors tended to cancel. Midpoints ran about 59, 72, 87, 59 and 35 seconds late. We used those examples to fix a **one-minute correction** for the [location test](locate-plan.md).

We knew the spacecraft positions, dates and predicted sky before the test. We checked tape availability and non-eclipse control signals. We fixed the rule before inspecting the target readings from Apollo 12 and 15. The six common eclipses were selected using the known geometry. The test asks how much position information their observed times contain. It assumes the events have already been identified.

## What went into the solver

* We [decoded](optical_raw.py) the [additional source tapes](optical-tapes.csv) and took one-minute medians. Apollo 15 used the three horizontal cells together. At Apollo 12 only cell 2 faced upward, so we used AX5. The [instrument diagram on slide 18](https://space.rice.edu/pdf/Brian_O%27Brien-Rice_and_Apollo_Dust.07.11.pdf#page=18) shows the different orientations. These are counts, without a conversion to irradiance.
* We took the midpoint of the longest central run below or equal to 10% of the median output in the outer hours. The [quality rule](locate-plan.md) allowed two missing minutes within a run and required bright readings within three minutes of each end. On 30 January 1972 a gap around 09:35–09:39 UTC cut through darkness at all three sites. The long remaining runs started in darkness, with no preceding bright sample close enough. The date failed the rule everywhere.
* The other five dates at each new site were within two minutes of the corrected model. The same ten also passed without the correction. At the actual sites, the [mean absolute errors](optical-residuals.csv) were 38.2 and 18.2 seconds with it, 26.4 and 59.9 without. Predicting from latitude and longitude zero with the correction gave 753.7 and 82.2 seconds. For the easier assignment test, the known order gave total squared error 11,208 s² against 6,772,668 s² for swapping the sites.
* [The fit](locate.py) starts at latitude and longitude zero. At each candidate it calculates when the last part of the solar disk disappears and when it first reappears. It averages those two times, adds the fixed correction and minimizes the sum of squared time errors over the five dates. It uses [DE440, lunar orientation and an oblate Earth](../geometry/README.md), a lunar radius of 1,737.4 km, zero elevation and no atmospheric refraction. Fixed UTC reception times include radio propagation and any clock error.

## How fragile is it?

With five measurements we can estimate two coordinates. Removing one date at a time changed the errors to 31–131 km for Apollo 12 and 23–161 km for Apollo 15. Removing the November 1974 eclipse moved both outside the 100 km limit. Latitude has much less influence on these times than longitude does.

A [separate implementation](verify_fit.py) used ellipsoid tangent planes, interpolated ephemerides, a 1° grid over the near side and a different optimizer. All 14 fits agreed within 0.03 km. This checks the arithmetic with shared physical assumptions and observations. It also checked 360 bearings at a radius of 100 km around each best fit. In the least constrained direction that displacement increased the root mean square time error by only 3.94 and 2.45 seconds. Multiple nearby positions remain plausible.

## What six bytes means

We packed the times after the test. Relative to the agreed [full moon times](../moons.csv), one unsigned byte per date stores the signed number of half-minutes plus 128. Zero means missing. The six bytes in chronological order are `70 00 71 74 60 63` for Apollo 12 and `88 00 8b 94 79 83` for Apollo 15, written in hexadecimal. They preserve the measured times exactly at the resolution of this method.

The [12-byte packet](https://grokagora.com/research/apollo/locate/times.bin) is the station-specific input for the location step. It excludes dates, model, preparation, code, the original tapes and the comparison coordinates. The [browser model](pack_locations.py) approximates midpoint versus three-dimensional position with ten quadratic coefficients per date. It samples 27 positions around the Earth-facing point, independently of the observations. The [browser tests](https://github.com/grokagora/website/blob/main/tools/check_locations.mjs) compare it with the full fit. This demonstrates a compact input for a specific task. No reduction in acquisition cost has been established.

## Related work and independent checks

[Apollo solar cells during eclipses](https://doi.org/10.1016/S0927-0248(00)00343-3) and [restoration of the monitoring data](https://ntrs.nasa.gov/citations/20130013608) predate this work. Researchers have considered [Phobos transits to locate a Mars lander](https://meetingorganizer.copernicus.org/EPSC2012/EPSC2012-326.pdf#page=2) and [spacecraft power telemetry for navigation](https://arxiv.org/abs/2610.28669). We make no priority claim. Our result concerns these two historical Apollo records.

* [Other instruments](checks.md). A 90-day search at Apollo 12 and another at Apollo 15 each ranked May 25, 1975 first. The Apollo 14–16 equipment delay was 23 minutes and missed the predicted range. The earlier seismic delay cannot simply be assigned to these thermometers.
* [Apollo 17 geophones](geophones.md). During the April 1977 partial eclipse, all four matched Apollo 15 best at +10 minutes. The eclipse ranked first among six usable full moons on the planned waveform test. The catalog count tied, and two full moons lacked coverage. The source of the vibrations remains open.
* [Searching an archive directory](directory-plan.md). We checked whether compressed lengths in the [Caltech v2 archive](https://data.caltech.edu/records/d7mk4-f8t44) could narrow the search without loading waveforms. The [daily scan](directory-days.csv) put April 4 seventh of 251 qualifying days at 05:00 UTC. November 6 and 7 ranked 26 and 27 at equal scores. The April date missed the top 1% requirement. The directory used 3,470,445 of 15,981,002,384 bytes. We had already examined separate waveform excerpts on these dates. Compressed length is sensitive to data gaps and encoding.

## Replay

From this directory use Python 3.12. The first three commands work on the published extracts. The two position calculations use the versioned dependencies in the scripts and the [pinned NAIF kernels](../geometry/eclipse.py). They download about 46 MB on the first run.

~~~sh
python3.12 -BS shield.py --check
python3.12 -BS optical.py --check
python3.12 -IBS verify_optical.py
uv run locate.py --check
uv run verify_fit.py
~~~

For a full replay, fetch the [shield tapes](shield-tapes.csv) and [additional solar-cell tapes](optical-tapes.csv) through the following commands. The independent halfword decoder checks the 110,282 retained records from all 61 tapes. The directory test requests only the end of the ZIP. The [temperature](checks.md) and [geophone](geophones.md) reports give their own replay steps.

~~~sh
python3.12 -IBS shield_raw.py --check
python3.12 -BS optical_raw.py --check
python3.12 -IBS verify_tapes.py
python3.12 -IBS directory.py --check
~~~
