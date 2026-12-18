# Could the astronauts’ feet account for the signal?

**The crew moved farther sideways on film while carrying the loose stem, yet the instrument registered less shaking.** A planted boot can push harder against the soil during a pull without moving sideways. At release the crew rise and the shaft moves in the same interval. We cannot apportion the seismic signal between them.

## What moved after the core was free?

We selected five-second scenes by watching three rover TV clips. We had already seen the [release trace](sight.md) and broad task comparisons. Times below are seconds into each clip. The last two columns are median changes in digital counts on the short-period and three-component long-period channels.

| Clip | Seconds | Visible action | SP | LP |
| --- | ---: | --- | ---: | ---: |
| [Extraction](https://apollojournals.org/alsj/a15/a15v.1641702.mpg) | 45–50 | Second astronaut approaches | 35.83 | 5.33 |
| | 50–55 | Joint rise and release | **106.88** | 10.32 |
| | 55–60 | Crew move apart and tip the stem | 98.46 | 7.02 |
| | 60–65 | Carry the horizontal stem | 50.55 | 4.87 |
| | 120–125 | Step in toward the rover | 56.88 | 7.81 |
| | 125–130 | Handle the stem | 34.31 | 4.99 |
| | 130–135 | Step out of view | 48.58 | 7.32 |
| [Disassembly](https://apollojournals.org/alsj/a15/a15v.1641942.mpg) | 80–85 | Separate drill head and stem | 30.19 | 2.89 |
| [Photography](https://apollojournals.org/alsj/a15/a15v.1642222.mpg) | 50–55 | Walk briskly across view | 71.69 | **13.78** |
| | 70–75 | Stand and turn for photographs | 65.47 | 6.37 |

During the carry, the dark area at leg height travels about 101 pixels across the image, versus 30 at release. The corresponding seismic readings are roughly half as large. At all three brightness thresholds the ordering holds. The [drill separates](https://apollojournals.org/alsj/a15/a15.coreextract.html#1642037) visibly around 82–83 seconds into the next clip. The [image tracks](uncouple.csv) show the bright left section dropping below the right. The five-second seismic reading during this equipment change was much lower than at release. The boots are out of frame.

During [photography](https://apollojournals.org/alsj/a15/a15.coreextract.html#1642300), the bright lower leg crosses about 130 pixels relative to the terrain while walking and 6 during the pose. The TV camera pans during the walk, the distance to the instrument changes and the other astronaut is offscreen. This is a comparison with an interval free of core extraction. It cannot isolate footfalls.

## What survives timing uncertainty?

Shift each film clock independently by up to three whole seconds. At five seconds the walk’s LP measure spans 11.68–13.78, above the release’s 6.61–10.32. **The ordering reverses with three-second windows** centered on the same scenes at the nominal alignment, 12.33 versus 16.18. Even the five-second SP ranges overlap at ±2 seconds, 58.97–96.09 versus 80.57–107.65. The large reading as the shaft tips could include vibration left over from the lift.

## Replay

Run `uv run --script boots.py --check` with FFmpeg and curl. The [scores](boots.csv) use the [same seismic measures](pulls.md), plus a check excluding frames at digital limits. Movie starts are approximately 09:51:04, 09:53:41 and 09:56:20 UTC from the [gate exchange](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641730), drill instructions and trench discussion. No seismic alignment was used.

[Visual spans](boots_motion.csv) are the 95th minus 5th percentile of the median horizontal pixel position sampled at 10 Hz. Subtract rover displacement in the first movie and the position of a bright ground feature in the last. We chose the regions by eye. Thresholds used above are below 35 gray levels near the dark suits and above 185 on the bright leg. The latter was visible by this rule in 38 of 50 walking frames. Lighting, shadows, two overlapping bodies and projection affect these measurements. They cannot resolve boot impacts or force.
