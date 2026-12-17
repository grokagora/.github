# Reproduce the archive checks

Use Python 3.12 and curl. Run from this directory. The programs use the [JAXA DARTS Apollo archive](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data), including its [Exabyte file inventory](https://data.darts.isas.jaxa.jp/pub/apollo/pse/). The larger originals stay in ignored .raw directories. The scripts with external dependencies have version pins for uv. Some commands rewrite the published tables, so run in a clean checkout and use `git diff` afterward.

## Offline

```sh
python3.12 -IBS check.py
python3.12 -IBS traverse/plot.py
```

The check reads the committed files. It repeats the minute scans, counts the low samples, compares modes and frames, reconstructs the temperature-step totals and checks the station-label and eclipse summaries. The chart plots each raw observation in its own row relative to a transcript time. It does not interpolate between samples.

## First-generation tape readings

```sh
python3.12 -B commands.py
python3.12 -IBS traverse/verify.py
python3.12 -B plate.py
python3.12 -IBS traverse/geometry.py
```

The [PSE tape format](https://darts.isas.jaxa.jp/missions/apollo/format/PSE_Tape_Format.html) packs 270 frames in each old-format record. In the detail tables, record and slot count from zero, giving a byte offset of 19456 × record + 16 + 72 × slot. Ground reception time is recorded at frame start, with January 1 counted as day one. The receiver number identifies an Earth station. Housekeeping is ALSEP word 33. Frame numbers 84, 26 and 41 supply AX4, AX5 and AX6. The thermistor is frame 30. See the [housekeeping map](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEPTapeDescription.pdf#page=117) and [sensor wiring](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB_Chg1-red.pdf#page=46).

The first decoder reads 32-bit words. Its station extracts retain flagged frames with a rejection reason and count only valid solar values in 0–255. Command verification uses [word 5 at 14 and word 46 at 12 and 15](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html). Accepted records have two leading zeros and a final one. The middle seven bits give the octal code. Code 177 is unassignable. See the [command book](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%23187%20-%20ALSEP%20Command%20Data%20Format%20Control%20Book_061976.pdf#page=79). A raw verification field of 0x0a7 thus gives 123 octal after removing the acceptance bit.

The [second decoder](traverse/verify.py) unpacks 16-bit integers and checks against the first decoder. The two zoom intervals are 11:57–12:06 on February 6 and 17:07–17:16 on August 1. In both, all sync, rate, flag, receiver, time-step, frame and station checks pass. The first tape also has isolated low counts elsewhere and an initial interval when the detector was off. The uniqueness statement applies to the reported moonwalk scans.

Cycle zero is the first Apollo 15 tape. The three later [input pairs](traverse/mornings.csv) cover the corresponding 24-hour windows at mean synodic intervals. We use the catalog's daily tape sequence, avoiding unrelated entries with anomalous start tags months outside the nominal record date. No filter for embedded station identity was applied to the primary counts. One of the later intervals [contains a station change](origin/README.md). For the broad solar scan within each day, minute starts allow five minutes for each flank and 156 seconds for the test. The plate series is independent of the solar threshold. We retain readings at the limits in the step counts. The counts labeled rail include 0, 1, 254 and 255.

## Other instruments and archive issues

```sh
uv run --python 3.12 traverse/seismic.py --rovers
uv run --python 3.12 traverse/longperiod.py
uv run --python 3.12 traverse/station8.py
uv run --python 3.12 identity.py --all
uv run --python 3.12 origin/compare.py --check
python3.12 -IBS ../../../../replication/five/calendar/triples/check.py --check
```

See the [short-period method](traverse/seismic.md), [fixed-gain controls](traverse/longperiod.md), [frame comparison](origin/README.md) and [three-station timing audit](../../../../replication/five/calendar/triples/README.md). The first two controls depend on the cached Apollo 14 miniSEED. The third compares the two Apollo 15 calls against alternate cuts during station 8. The 87-file scan can download about a gigabyte. The October comparison alone needs only two tapes. Exact hashes of remote waveform products can change if the provider repacks them.

## Eclipse and shutdown extracts

```sh
python3.12 -B readings.py
python3.12 -IBS work.py --check
uv run --python 3.12 analysis.py
uv run --python 3.12 model.py
python3.12 -IBS last/last.py --check
```

The earlier decoder compares solar counts with [the first extracts](../../README.md) and [partial events](../README.md) before writing the additional channels. The [later reader](work.py) uses the [normal work-tape format](https://darts.isas.jaxa.jp/missions/apollo/format/Work_N_Format.html) and [seven source hashes](work-tapes.csv). It checks station codes, discards conflicting overlaps and returns 41,735 rows. Omit `--check` to rewrite work.csv.gz. The analysis and model use the published extracts offline once the dependencies are installed. The [shutdown study](last/README.md) checks an eighth tape separately.
