# Reproduce the checks

Use Python 3.12 from this directory. The downloads use curl. Larger sources remain in ignored .raw directories. The [parent replay](../replay.md) describes the tape format, the radio clock and the original visit, shift and eclipse checks. A clean checkout lets you compare the generated results with git diff.

For the new comparisons, see [crew and stem motion](nearby/free.md), [posture and soil tests](nearby/brace.md), [frequency](nearby/flex.md), [the antenna in rover TV](helix.md) and [the ion detector heater](night/side.md).

## Recorded samples and geometry

```sh
python3.12 -IBS ../check.py
python3.12 -IBS check.py
python3.12 -IBS plot.py
python3.12 -IBS geometry.py
python3.12 -IBS antenna.py
python3.12 -IBS panorama.py
python3.12 -IBS borehole.py --check
python3.12 -IBS borehole_plot.py
python3.12 -IBS night/chart.py
```

Adding `--fetch` to geometry.py requests the two minute series again from the [JPL Horizons API](https://ssd.jpl.nasa.gov/api/horizons.api). The horizontal direction is clockwise from north. Both requests use zero altitude at approximate landing-site coordinates. See [the TV alignment](sightline.md) for the video comparison.

## Original tapes

```sh
python3.12 -IBS field.py --check
python3.12 -IBS orbit.py --check
python3.12 -IBS daylight.py
python3.12 -BS plate.py
python3.12 -IBS television.py
uv run --python 3.12 --with numpy==2.5.5 python -B ignition.py --cache .raw
uv run --python 3.12 --with numpy==2.5.5 python -B nests/nests.py --check
```

The [magnetometer decoder](field.md) and [spacecraft comparison](orbit.md) can share the same cache. The plate script imports the local daylight module. The TV replay requires ffmpeg. Daylight and plate use [JAXA](https://data.darts.isas.jaxa.jp/pub/apollo/pse/) checksums from [the earlier index](../stations.csv), [the new selection](fresh.csv) and [the ascent list](ignitions.csv). We do not bridge tape boundaries when checking flanks. Sample counts and pair counts are different measures. Each qualifying reading is counted only once even if two other readings match.

Check the [initial thermometer values](probes/matching.md) from the probes directory and the [three seismic minutes](nearby/README.md#replay) from nearby. The [short-period dips](nearby/pause.md#replay) and [other speech turns](nearby/speech.md#replay) use the same deployment tape.

The [TV movement comparison](nearby/boots.md#replay) and [matched extraction tests](nearby/match.md#replay) use the first two Apollo 15 tapes. The [shunt current comparison](night/shunt.md#replay) reuses the night receiver files.

## Seismic results

From the night directory, use the commands in [the annual study](night/README.md). The [nest rates](nests/README.md) use the [expanded lunar event catalog](https://pds-geosciences.wustl.edu/missions/apollo/seismic_event_catalog.htm). The [other sensor modes](night/axes.md#replay), [tracking stations](night/receivers.md#methods-and-replay) and [thermal outage](night/heater.md#replay) have separate checks.
