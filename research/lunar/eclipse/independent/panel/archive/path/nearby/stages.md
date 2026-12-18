# The same core, two different jobs

**Apollo 15's seismometer recorded more motion while the crew were pulling the core out than while they were taking it apart.** A January 1972 NASA study set the times for both jobs. We can make this comparison without choosing a single spoken count or seismic peak.

## An older clock for the comparison

Both crew timelines in the [Time and Motion Study](https://ntrs.nasa.gov/api/citations/19730008096/downloads/19730008096.pdf#page=64), printed pages 57 and 58, put the start of recovery at mission time 164:07:07 and its end at 164:17:57. The next 18 minutes 45 seconds were allocated to disassembly, with one astronaut taking photographs for part of that time. The study also [flags poor TV coverage](https://ntrs.nasa.gov/api/citations/19730008096/downloads/19730008096.pdf#page=9). It provides a historical task classification based on mission records. It supplies no additional seismic data.

| Task on August 2 UTC | Complete ten-second blocks | Short-period median | Long-period median |
|---|---:|---:|---:|
| Recovery, 09:41:07–09:51:57 | 65 | 52.09 | 6.93 |
| Disassembly, 09:51:57–10:10:42 | 112 | 37.84 | 5.05 |
| Disassembly excluding 09:55:43–10:02:35 for photography | 70 | 32.59 | 4.86 |

The short-period median was 38% higher during recovery, or 60% higher when excluding the photography interval from disassembly. Dropping frames at digital limits leaves these medians unchanged. Walking, posture, the distance from the instrument and work with other hardware all changed. The end of recovery also includes part of the [filmed release](sight.md), whose seismic activity continues into disassembly.

## Do counts still stand out within a task?

We used the [earlier account of the extraction](https://apollojournals.org/alsj/WOTM/WOTM-Drilling.html#A15DC2) to restrict each comparison to the same part of the job. A win means the ten seconds starting at a count had more short-period seismic motion than the ten seconds starting at another crew turn. Ties count half. Both starts have to be in the same row.

| Technique or activity | Start, mission time | Counts | Other turns | Wins out of pairs |
|---|---|---:|---:|---:|
| Elbows under handles, including rests | 164:09:26 | 5 | 34 | 156.5 / 170 |
| Lift with shoulders | 164:14:32 | 2 | 12 | 19 / 24 |
| Grip the stem | 164:15:53 | 2 | 6 | 5 / 12 |
| Break and TV adjustment | 164:16:22 | 0 | 6 | — |
| Resume extraction | 164:17:02 | 2 | 12 | 18 / 24 |
| Final effort, ending 164:18:05 | 164:17:45 | 1 | 1 | 1 / 1 |

**The pooled comparison passed at 86.4%. One of five stages failed.** The 29 seconds of work gripping the stem had strong motion throughout, with just two complete ten-second blocks. Counts lost more pairs than they won there. The long elbow stage accounts for 170 of 231 pairs. Dropping that entire stage leaves 43 of 61, or 70.5%.

Restricting to windows wholly within a stage gives 85.2% overall. Applying both restrictions together, dropping the elbow stage and requiring complete windows inside the stage, leaves only 18 wins out of 33 pairs (54.5%). Five-second windows give 88.5%. The original ten-second result on the long-period instrument is 73.6%. These comparisons reuse overlapping windows and the same twelve counts. They are descriptive fractions, with no independent-trial interpretation. A [camera motion check](pan.md) addresses another source of vibration.

## Replay

[Plan recorded before this comparison](https://github.com/grokagora/.github/blob/064b1a1/research/lunar/eclipse/independent/panel/archive/path/nearby/stages-test.md) · [Task scores](stages.csv) · [Pair results and omissions](stages_pairs.csv) · [Code](stages.py)

Use the [original tape and frame measures](pulls.md#replay) and the [technical transcript starts](voice.csv). Begin consecutive blocks at each listed start, dropping partial blocks at the end of each interval. For the restricted disassembly comparison restart after the photography break. No complete ten-second task block failed the 80% coverage cut. The stage table uses all 83 speech starts, including those with windows crossing a boundary. Run with Python 3.12 and NumPy 2.5.5.

```sh
uv run --python 3.12 --with numpy==2.5.5 python -B stages.py --check
```
