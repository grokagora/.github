# Another landing site still saw daylight

**One normal reading from Apollo 14 falls between the two low Apollo 15 readings.** The same tracking station in Australia received all three. Five days later, when Earth blocked the Sun, all three channels went nearly dark together.

![The unattended Apollo 14 station returned 26 between readings of 1 and 0 at Apollo 15. During the August 6 eclipse the same channels returned 1, 0 and 0.](simultaneous.svg)

## A nine-second comparison

At 17:10:43 UTC on August 1, 1971, the [Apollo 15 pilot asked about the level](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473643). At 17:10:44.041, the third solar cell at the unattended Apollo 14 station read 26, exactly its ten-minute median. **5.862 seconds later** the corresponding cell at Apollo 15 read zero, down from 44.

Across ten minutes centered on the question, all 67 solar readings from Apollo 12 and 14 were within one count of their own channel medians. At Apollo 15, 31 of 33 readings equaled their medians. The other two were 1 and 0. [See the readings in time order](simultaneous.csv).

In February, Apollo 12 provided the daylight check. Between the [first and last low readings at Apollo 14](../traverse/detail.csv) on February 6, the upward-facing cell at Apollo 12 reported **69, 69, 69**. It read 69 in all eleven samples from 11:56 to 12:06. The two other cells at Apollo 12 pointed in [different directions](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2008GL037116).

## When all three stations lost sunlight

From 19:40 to 19:50 UTC on August 6, all three stations were inside [Earth’s shadow](../../../../geometry/contacts.csv). All **99 readings** from their nine cells were between zero and three. Apollo 15 returned the exact August 1 pair in all eleven scans of cells 2 and 3. Apollo 14 cell 3 read zero in all eleven. From 22:15 to 22:25, after the eclipse, all 99 readings were at least 15.

The contrast argues against a simultaneous loss of sunlight across the sites or a failure affecting all links at the tracking station. Values near the bottom of the electrical range can repeat for several reasons. The sites sample at different times, and the transmissions share ground equipment. This comparison cannot exclude an individual equipment fault, establish continuous shade between samples or identify what blocked the light. The [plate-temperature test](shade.md) addresses one kind of local electrical interruption.

## How to verify

[The tape format](https://darts.isas.jaxa.jp/missions/apollo/format/PSE_Tape_Format.html) stores the tracking station in bits 4–7 of long word 2. [The ALSEP processing guide, table 3-1](https://repository.hou.usra.edu/server/api/core/bitstreams/d1803825-32b9-4fe7-a5c3-cbf3cedd4f9c/content#page=19) maps code 5 to Guam and 3 to Carnarvon, Australia. Both February recordings carry 5. All August recordings carry 3. These are Earth station codes. The [lunar station IDs](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html) are separately encoded in the transmitted signal.

The [audit](simultaneous_audit.csv) covers 10,930 frames and 365 solar readings on eight [JAXA tapes](https://data.darts.isas.jaxa.jp/pub/apollo/pse/). Each ten-minute series has 11 complete five-bit IDs agreeing with its file, a continuous frame counter, a single receiver and frame spacings of 600–608 ms. The replay rejects read errors, bit-error flags, clock substitutions and invalid housekeeping counts. Times are frame receipt tags without a fitted offset or light-time correction. We selected the comparison windows after identifying the visits. Counts are specific to each channel and solar angle.

Run [the replay](simultaneous.py) from this directory. It verifies checksums and downloads missing tapes. Add `--cache DIR` to point to a local collection. Omit `--check` to regenerate the two tables.

```sh
python3.12 -IBS simultaneous.py --check
python3.12 -IBS simultaneous_plot.py
```
