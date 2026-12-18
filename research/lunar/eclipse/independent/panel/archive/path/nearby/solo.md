# The day before the core came free

On August 1, 1971, the commander tried to lift the drill string alone. The [surface journal](https://apollojournals.org/alsj/a15/a15.sta8.html#1482946) marks two grunts 18 seconds apart. We fixed those times before measuring this pair. **Both ten-second windows had higher short-period seismic motion than the median for the ten other radio calls.**

![Seismic scores around the two earlier pulls and the apparent rise of a bar in the television picture](solo.svg)

The crew [returned together the next day](pulls.md). The earlier attempts give us a separate episode on the same instruments, without relying on spoken counts to identify effort. The rover camera provides a different measurement.

## The first lift on film

[Watch at about 69 seconds](https://apollojournals.org/alsj/a15/a15v.1482841.mpg). A bright horizontal feature between the commander's boots rises and stays higher. The camera moves too. We tracked two patches of terrain on opposite sides of the action and subtracted their mean vertical movement.

| Movie time | Median image row | Median corrected row | Rise from first interval |
| --- | ---: | ---: | ---: |
| 68.5–69.7 s | 128 | 128 | 0 px |
| 70.5–71.7 s | 123 | 123.5 | 4.5 px |
| 72.5–74.0 s | 119 | 121.25 | 6.75 px |

We chose the intervals and image region by inspection. At all three tested widths the corrected rise was 6.5–6.75 pixels. The feature is consistent with the exposed drill hardware. Occlusion, shifting illumination and movement of the suit complicate its identification. We cannot translate this into a length of core extracted. The camera pans away around the second effort.

The commander's statement that he will try is audible around 67 seconds, with the first exertion near 70. His request to wait comes around 85 seconds. These correspond to journal times 148:29:46, 148:29:49 and 148:30:05. The timing uncertainty is several seconds. The [original technical record](https://apollojournals.org/alsj/a15/AS15_TEC.PDF#page=886) combines the efforts with longer turns beginning at 148:29:46 and 148:30:03. It gives no separate timestamps for the two grunts. We used the journal labels without shifting them to coincide with peaks.

## How specific was the match?

| Ten seconds centered on each label | 18:03:49 UTC | 18:04:07 UTC | Median of ten other starts |
| --- | ---: | ---: | ---: |
| Short-period channel | 77.47 | 85.24 | 63.35 |
| Three long-period channels | 8.35 | 9.97 | 6.69 |

The [test plan](https://github.com/grokagora/.github/blob/bcf9643/research/lunar/eclipse/independent/panel/archive/path/nearby/solo-test.md) keeps the 18-second spacing fixed. Only **two of 73 placements**, the original and one second later, have a weaker short-period score at least as large as the observed pair's 77.47. The comparison is less distinctive on the long-period instrument, at 14 of 73. Both channels still beat the other calls' median at every shift from −3 to +3 seconds for these centered windows. Removing frames that touch a digital limit leaves the primary values unchanged. With ten seconds starting at each grunt, the short-period pair ranks 10 of 73.

This is a local comparison with overlapping windows. Prior work had already examined broader motion during the moonwalk. A [later call asking for photographs](https://apollojournals.org/alsj/a15/a15.sta8.html#1483045) scores 102.44, higher than either effort. The measurements can pick up walking and other work. They do not uniquely identify pulling.

A [comparison at similar motion on three axes](solo_match.md) found three later comparison windows across the two efforts. Neither effort had a close match among nearby speech starts clear of both effort windows.

## A direction test failed

We [specified a second test](https://github.com/grokagora/.github/blob/ee46208/research/lunar/eclipse/independent/panel/archive/path/nearby/direction-test.md) using the two horizontal channels. The principal axes during the solo efforts differed by 29.83°, barely inside the 30° criterion. On August 2 the counting windows resembled the solo pattern more closely than other crew calls in **52.3%** of comparisons, below the two-thirds target. At five seconds the result was 52.8%. [Scores](direction_scores.csv) · [Window data](direction.csv)

We can associate increased motion with the work. We cannot infer direction to the drill from this test or separate an astronaut’s footing from the force on the stem.

## Replay

[Radio marks and complete time grid](solo.csv) · [Timing checks](solo_scores.csv) · [Frame measurements](bar.csv) · [Three stages](bar_stages.csv)

The [seismic comparison](solo.py) uses the [same frame measures](pulls.md#replay) and the [August 1 JAXA tape](https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/pse.a15.1.1). For the [film](solo_tv.py) decode 352 × 240 grayscale frames at 10 per second using FFmpeg. Use the brightest horizontal run of 5, 7 or 9 pixels in columns 185–217 and rows 111–134, with zero at the top left. The table uses 7. Use normalized correlation against the 69-second frame in rows 153–212 and columns 35–123 and 248–325. All ground matches in the reported intervals exceed 0.88. The full table also includes the approach and departure from the fixed crop. Outside the three intervals the brightest run can be a different feature.

The [horizontal comparison](direction.py) uses within-frame differences and excludes clipped horizontal frames. Each matrix of mean products is divided by its trace. The angle of its principal axis is expressed modulo 180° in sensor coordinates.

```sh
uv run --python 3.12 --with numpy==2.5.5 python -B solo.py --check
uv run --python 3.12 --with numpy==2.5.5 python -B direction.py --check
uv run --python 3.12 --with numpy==2.5.5 --with scipy==1.18.1 python -B solo_tv.py --check
python3.12 -IBS solo_plot.py
```
