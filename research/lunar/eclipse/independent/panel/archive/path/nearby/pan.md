# Could the rover TV camera account for the signal?

On August 6, 1971, [Houston described checking the seismometer](https://www.apollojournals.org/afj/ap15fj/24a-day12_p23-uv-photos.html#2621648) for movement after sending pan commands to a failed TV system. They saw no response. Could camera motion during the [August 2 extraction](pulls.md) explain the association with counts?

**Two counting turns survived a strict screen for no visible pan.** Both scored above all 14 other crew turns passing the same screen. The first is at 09:43:51 UTC and the second is the filmed release at 09:51:52. Keeping only turns that pass at all three tested alignments leaves those same two and 13 comparisons. Twelve of the 13 come from the first clip. The one in the last clip starts three seconds before the count and overlaps it. These small, overlapping samples cannot isolate the source of the vibrations.

| First ten seconds after speech | Counts | Others | Median SP, counts | Median SP, others | Count wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| No pan detected | 2 | 14 | 94.17 | 41.09 | 100% |
| Some pan detected | 4 | 34 | 79.47 | 53.60 | 81% |
| Excluded for missing or ambiguous images | 6 | 23 | | | |

In five seconds, three counts pass the no-pan screen and win 94% of comparisons with 16 other turns. Wins compare every count to every other crew turn in the same group, sharing ties. A stalled motor could vibrate with a steady picture. Moving people, camera jitter, image quality and slow pans can also fool the screen.

The strongest count at 09:47:44 overlaps a camera pan. Splitting it after inspecting the ten-second result gives 20 of 20 moving steps followed by zero of 20, with short-period scores of 110.20 and 114.57. Sampling the movie two seconds earlier flags movement in both halves. This particular count remains ambiguous.

## Replay

Run `uv run --script pan.py --check` with FFmpeg and curl. The [script](pan.py) uses the [same four movies](sight.md) and [83 technical transcript turns](voice.csv). Approximate movie starts in seconds after 09:43 UTC are 44, 231, 378 and 484. Non-count anchors include the treadle discussion, the wrench trip, TV trouble and the gate exchange. These are rounded estimates. The [results](pan_scores.csv) also shift image selection by ±2 seconds, keeping seismic times fixed.

At four frames per second, track 16 tiles of 22 × 22 pixels between consecutive frames. Search ±12 pixels by normalized cross-correlation. Require standard deviations of at least five gray levels and correlation of at least 0.65. Keep at least three shifts within one pixel per axis of the median. Flag motion at three or more pixels along either axis of their median. Use the latest clip covering the entire window. Exclude a [window](pan.csv) if any step is unresolved or no single clip covers it. The five-second rows at offset 5 are the exploratory second halves.
