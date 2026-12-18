# Does switching off the cells imitate the August 1 cooling?

At Apollo 15, switching off the solar-cell amplifiers drove all three outputs to zero while **the plate temperature channel stayed flat**. During a partial eclipse that same year, the plate channel moved ten counts toward cold starting at the same reading. The plate's response during the 1971 crew visit therefore carries information beyond the two low cell samples. The measurements cannot identify a person or object.

## Two controls on the same hardware

The [detector schematic](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=131) and [operating description](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=128) show how command 031 switches the cell amplifiers while the plate thermistor AX2 keeps reporting. Higher AX2 counts indicate cooling. Times below are UTC frame tags. The channels are sampled in sequence.

| Apollo 15 event | AX4, AX5, AX6 in counts | AX2 in counts |
|---|---|---|
| 1977 Sep 30, 17:42:28.455, verified command 031 | 48, 49, 60 in each of 22 cycles before the command. All 66 samples zero in the following 20 minutes. | 91 in every one of the 44 readings across the 40-minute window |
| 1977 Apr 4, 03:02:54.783, partial eclipse underway | 45, 45, 55 near the selected reading, falling to 42, 41, 50 | 91 → 93 → 96 → 98 → 101 at roughly 54-second intervals |
| 1971 Aug 1, crew inspection | 48 → 1 → 0 → 48 on AX4, AX5, AX6, AX4 respectively | 244 → 247 → 254 → 252 |

The [shutdown tape](https://data.darts.isas.jaxa.jp/pub/apollo/pse/wtns/wtn.21.4) and [April extract](../work.csv.gz) give [these control readings](cutoff.csv). The April comparison starts at the first AX2 value of 91 in that extract. We selected it for its similar starting count. The eclipse had already begun, so the two controls differ in thermal history. One commanded shutdown six years after the visit tests a particular electrical mechanism. It leaves other transient faults, including changes in the plate circuit itself, open.

## Could nine seconds of shade explain the thermal excursion?

In the [visit frames](../traverse/hadley-detail.csv), the two low readings are 9.057 seconds apart. Neither measures when the light changed. Five days later the [August 6 eclipse](../../../../geometry/contacts.csv) took the same detector through the same temperature range in both directions. The [plate counts](../temperatures.csv.gz) rose from 238 to 249 in 54.338 seconds at 18:09:11.563 and fell from 245 to 235 in 54.337 seconds at 22:00:07.449, just after sunlight fully returned.

Assume that the plate loses heat at similar rates at similar temperatures, and that each [solar-cell output](../../../optical-raw.csv.gz) approximates incident power. Subtract the warming slope from the cooling slope and scale by the ratio of visit daylight to the difference in cell output. For AX4 this gives a full-shade response of `(0.202437 + 0.184037) × 48 / (86.9 − 24.1) = 0.2954` counts per second.

[Replay](shade.py) uses 53–56 second intervals whose endpoints lie between 235 and 254 inclusive, then widens the lower limit to 225, 215 and 200. It averages slopes and midpoint cell readings separately before and after 20:00 UTC in the 17:00–23:00 window, interpolating the cell samples linearly. All three cells and four overlapping choices of temperature range give **0.272–0.295 count/s**. At that rate 9.057 seconds supplies only **2.46–2.68 counts** before any recovery. The observed rise was ten. A longer obstruction could account for the difference under these assumptions.

### Sensitivity to recovery

Let excess counts above 244 rise at the estimated rate during a single full shadow and decay continuously in proportion to the excess. For each decay time, solve for start and end to reproduce the +3 at 17:10:43.262 and +10 at 17:11:37.598. Check the resulting interval against the four light readings. Relative to the +3 frame, the start must fall between −21.735 and −2.416 seconds and the end between +6.641 and +32.601 seconds.

| Assumed decay time | Required durations across all 12 calculations | Fit the four light samples |
|---|---|---|
| No recovery over this interval | 33.9–36.8 s | 12 / 12 |
| 1,000 s | 35.5–38.5 s | 12 / 12 |
| 243.5 s | 40.6–43.9 s | 11 / 12 |
| 120 s | 47.4–51.1 s | 0 / 12 |

The 243.5-second value comes from the first observed recovery step, +10 to +8 in 54.337 seconds. The one miss at this setting is 0.047 seconds, smaller than the timing precision of this method. The remaining cases are sensitivity examples. Slow recovery fails to reproduce the observed two-count drop, and fast recovery requires shade after the return of a bright AX4 reading. [Scenario results](shade.csv) share data and assumptions. The fractions are neither probabilities nor independent trials.

**The duration is unresolved.** A whole-station eclipse and a local obstruction can differ in conduction, solar angle and heat flow into the plate. Integer readings, the assumed baseline and a possible thermal lag further limit this calculation. A direct timing claim would require more than the fitted durations.

## Could the same response fit the second visit?

There are two ways to check the model against the [return visit](sightline.md). First use the 243.5-second recovery time and a fixed 244-count baseline to predict the next 17 plate readings after the step used to determine it. The [root mean square error](cooling.csv) is 0.95 count. Fifteen of the seventeen observed readings are higher, so the model generally predicts a faster recovery than we see.

Next take the four-count cooling step from 17:27:55.660 to 17:28:49.997. The three solar samples inside this interval are all bright. Could a single shadow have fallen entirely between samples? For an assumed full response, the same decay time and the eclipse rates above, the [maximum possible steps](blind.csv) are as follows.

| August 1 interval UTC | Time available | Cooling at next plate reading |
| --- | ---: | ---: |
| 17:27:55.660 to 17:28:02.301 | 6.64 s | 1.46–1.59 counts |
| 17:28:02.301 to 17:28:28.262 | 25.96 s | 6.12–6.65 counts |
| 17:28:28.262 to 17:28:47.582 | 19.32 s | 5.00–5.43 counts |
| 17:28:47.582 to 17:28:49.997 | 2.42 s | 0.65–0.71 counts |

Both middle intervals have room. A full shadow ending just before the bright sample at 17:28:28 would need about 15–17 seconds. The [television record](https://apollojournals.org/alsj/a15/a15v.1475315.mpg) near 49–75 seconds into the clip shows the astronaut crossing the station in projection. The cells are unresolved, and the reading at the end of that interval was bright. Two suspect telemetry frames just before 17:28:47 and the small temperature change make any reconstruction tentative. This is a feasibility calculation. We have no direct light loss at the second visit.

## Replay

Run `python3.12 -BS cooling.py --check` for the [recovery and return model](cooling.py). For a gap of length g ending w seconds before the plate measurement, the largest step for rate r and time constant t is r × t × (1 − exp(−g/t)) × exp(−w/t). This assumes the whole gap is shaded, with instantaneous light transitions and one common response across the plate. The last two columns give the minimum duration in seconds for three and four counts under those assumptions, including values longer than the available gap.

Run `python3 -B shade.py --check` with Python 3.10 or later. This checks both CSVs and uses the [existing decoder](../last/last.py) to verify the terminal tape hash and frame sequence. Add `--tape wtn.21.4` for offline replay. Omit `--check` to regenerate the tables.
