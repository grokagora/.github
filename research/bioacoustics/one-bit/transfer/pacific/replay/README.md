# Which recorder matches these timestamps?

This standalone replay compares two waveform methods on 58 ten-minute windows across 19 UTC dates. Each method uses a set of manual pick times to choose among synchronized station recordings. The archived tables and source code provide the station references. This experiment tests consistency with those references. It cannot locate a whale, measure call detection across unreviewed audio or establish transfer to new positive stations.

## Run from the official sources

Use Python 3.12 and curl in this directory. The full command retrieves about 199 MB into a reusable cache. It downloads three pinned annotation tables and 180 one-hour miniSEED files. No credentials, fitted model or saved score arrays are required. The pinned miniSEED reader may emit a deprecation warning.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -B station.py cache results --extra inputs/candidates.csv
(cd results && shasum -c ../expected/SHA256SUMS)
```

The [expected summary](expected/summary.csv) and [coverage](expected/coverage.csv) are included for inspection. The checksums cover all four output CSVs for the full five-station command. To reproduce only the original two-station comparison, omit `--extra inputs/candidates.csv`. That run needs about 83 MB.

## Offline use

After the first run, transfer the cache and this directory to a machine with the dependencies installed. The offline switch refuses network access. The same results can also be generated from the original decoded arrays by passing each root with `--pcm`. Each root contains `STATION/CHANNEL/YYYYMMDDTHH.npy` files, shaped 720 × 1,000 in little-endian signed 32-bit counts. In that case the cache only needs the annotation tables named `AXBA1.csv`, `HYSB1.csv` and `extension.csv`.

```sh
python -B station.py cache replay --extra inputs/candidates.csv --offline
python -B station.py cache replay-pcm --extra inputs/candidates.csv --offline \
  --pcm "$first" --pcm "$second" --pcm "$additional_stations"
```

Use either command according to the inputs available. To specify a different inventory, use a CSV with the columns in [candidates.csv](inputs/candidates.csv). Rows identify an OO station, sensor and UTC start of hour, a validity flag and a SHA-256 digest of the decoded PCM bytes. The last column checks the corresponding single-sweep queue and may be omitted for an independent inventory. Only the two documented source stations can receive a positive source label.

## Results

The table gives credit on individual windows and after pooling each date's distinct marked bins. When several stations share the highest adjusted score, each receives equal fractional credit. The two sensors share the same windows.

| Candidate recordings | Sensor | Single sweep, windows | Energy, windows | Single sweep, dates | Energy, dates |
| --- | --- | ---: | ---: | ---: | ---: |
| Original pair | HDH | 58/58 | 58/58 | 19/19 | 19/19 |
| Original pair | HHZ | 58/58 | 31/58 | 19/19 | 10/19 |
| All available | HDH | 52/58 | 58/58 | 19/19 | 19/19 |
| All available | HHZ | 52.5/58 | 25/58 | 19/19 | 7/19 |
| All five required | HDH | 34/39 | 39/39 | 14/14 | 14/14 |
| All five required | HHZ | 35/39 | 14/39 | 14/14 | 4/14 |

The single sweep was selected after examining the original pair. The broader comparison adds competitors, with the original positive sources still known. AXBA1 supplied 33 of the 58 windows and HYSB1 supplied 25. On dates, the majority source was HYSB1 with 11 of 19. All six extension dates have the same nominal source. On the fully covered subset HYSB1 supplied 21 of 39 windows and nine of 14 dates.

## Sources and coverage

The [OO network](https://doi.org/10.7914/SN/OO) recordings come through [EarthScope](https://service.earthscope.org/fdsnws/dataselect/1/). HDH is differential hydrophone pressure and HHZ is vertical ground velocity. The [primary inventory](inputs/hours.csv) covers the original two stations. AXCC1 and AXEC2 add 19 hours on each sensor. HYS14 adds 14 hours on each sensor. The program checks all 129,600,000 decoded signed samples against hourly SHA-256 digests from the original acquisition and verifies every selected queue.

The [whaletracks repository](https://api.github.com/repositories/416066716) supplies the three source tables via immutable [Git blob IDs and SHA-256 digests](inputs/annotations.csv). The HYSB1 table repeats every AXBA1 pick. The replay removes these repeated timestamps from HYSB1 and uses the [documented windows](inputs/provenance.csv) to assign the original marks. Of 53 original windows, six have no picks and four lack paired coverage on 26 December 2020. The remaining 43 contain 1,860 eligible marked bins. Six additional dates contribute 15 occupied UTC windows and 522 marked bins. There is one marked UTC hour per date.

## Scoring and outputs

Each 200 Hz clip is five seconds long. Subtract its own mean before polyphase resampling to 100 Hz. Both methods use all complete clips to compute five-minute normalization statistics, then omit the first minute of each hour from scoring.

- **Single sweep** applies a Tukey taper and correlates the clip with a 2.25-second complex sweep descending from 30 to 15 Hz. Divide peak squared magnitude by its five-minute median with a small floor. Select the top 71 of the 708 eligible clips per hour. The inventory preserves the original permutation offsets for breaking ties at seed 20261216. No ties occurred at the quota.
- **Energy** applies a symmetric 15–27 Hz Butterworth magnitude response to the centered, resampled clip. Divide by the five-minute mean absolute filtered amplitude over indices 10 through 489. Rank each clip's mean squared normalized amplitude within the hour, averaging exact ties. The percentile is (rank − 0.5) / 708.
- **Assignment** uses each distinct five-second bin containing a timestamp once. For each station, subtract mean reference credit from mean marked credit. Reference bins are eligible bins in the same hour with starts at least ten seconds from every picked bin. The station with the largest difference wins. Date scores pool the bins before comparing. The calculation uses integer numerators so exact ties survive the comparison.

`assignments.csv` gives each station's hits, adjusted score, rank and winners. For energy, hits are sums of percentiles. The source credit and the unadjusted source credit are repeated on all candidate rows for a unit. Filter to `station == source` before aggregating. `summary.csv` includes source-specific and combined results, `coverage.csv` records the exclusions and `queues.csv` records hourly queue digests and cutoff ties.
