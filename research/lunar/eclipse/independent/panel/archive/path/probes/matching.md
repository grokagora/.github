# How often did the other tapes start at the same readings?

The [two station visits](README.md) began with the same six closest measurements in the preceding cycle. The sunshield sensors read 172 and 166, the cell plate 244 and the three solar channels 48, 33 and 44. Thirteen usable intervals on the deployment tape start there. Two end in the paired change. None of the other 37 tapes have an exact six-channel match.

| Start of interval | Deployment | Twelve later mornings | All 37 other tapes including those mornings |
| --- | ---: | ---: | ---: |
| Any accepted pair | 1,580 | 18,805 | 57,289 |
| AT1 = 172 | 92 | 846 | 1,548 |
| AX2 = 240 to 253 | 209 | 1,176 | 1,964 |
| AT1 = 172 and AX2 = 244 | 16 | 0 | 5 |
| Both within one count of 172 and 244 | 44 | 0 | 116 |
| Both within three counts | 107 | 405 | 783 |
| All six within three counts | 106 | 0 | 84 |
| All six exact | 13 | 0 | 0 |

All five exact two-channel matches and all 84 near six-channel matches on the other tapes come from August 31, 1971. None show the paired change. The twelve later mornings are useful for assessing usual sensor variation, but cannot resolve an effect specific to the starting values. Intervals overlap, and these filters were chosen after seeing the events.

Only [four intervals](matching_events.csv) across the 38 selected tapes combine a fall of at least two AT1 counts with a rise of at least two AX2 counts. Two are the station visits, with changes (−3, +3) and (−3, +4). The other two, both (−2, +8), fall during the [eclipses](../../../../../geometry/contacts.csv) of June 4, 1974 and November 18, 1975. They began at different values and lower cell outputs. This shows that the two channels can move in these directions under real cooling. The [eclipse response](shield.md) is too slow to account for the fast recoveries under a single thermal model.

The count 169 itself is ordinary. On the other tapes 876 paired intervals end there, none starting at 172. Converting 172 to 169 changes two bits of the eight-bit word. That excludes one flipped bit **if the undisturbed value was 172**. A true reading of 171 would be one flipped bit away. A sensor or conversion effect can also change more than one bit. The [nearby fault](readings.csv) on the return visit still matters.

## Replay

Run `python3.12 -IBS matching.py --check` from this folder. Omit `--check` to rewrite [counts by tape](matching.csv) and [event details](matching_events.csv). The [decoder](../../../../shield_raw.py) checks files against the [station](../../stations.csv) and [morning](../fresh.csv) manifests. The `other` total combines `stations` excluding deployment and `fresh`.

As in [the earlier comparison](thermal.py), use adjacent AT1 and AX2 samples 1.80–1.83 seconds apart, then adjacent pairs 53–56 seconds apart on each tape. Assign the other four readings closest to the starting AT1 by nominal slot offset with a 20 ms tolerance. AX4 is 33 slots earlier, AX5 one earlier, AX6 14 later and AT2 15 later. The event table lists exact AT1 and AX2 starts, any 172 to 169 AT1 steps and every paired change. Times are AT1 ground receipt in UTC.
