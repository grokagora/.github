# Did the mission transcript already give that time?

Yes. The [technical transcript, tape 106/23](https://apollojournals.org/alsj/a15/AS15_TEC.PDF#page=998) places the two counts in a single turn at 06 20 13 44. That is day 6, hour 20, minute 13, second 44. Adding [mission range zero](https://www.nasa.gov/wp-content/uploads/static/history/alsj/a15/ap15mr.pdf#page=12) gives August 2, 09:47:44 UTC. No seismic alignment was used to set this clock.

The [mission commentary, 476/1](https://apollojournals.org/alsj/a15/AS15_PAO.PDF#page=796) also contains both counts, but credits the commander. The technical transcript and [edited journal](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641344) credit the pilot. The speaker attribution is uncertain. The accounts derive from the same conversation.

* [Listen around 54 seconds](https://apollojournals.org/alsj/a15/a15v.1641251.mpg). Two counts are audible. The camera shows the rover and ground. The crew later [discussed the failed tilt](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641638).
* [Watch around 50 seconds](https://apollojournals.org/alsj/a15/a15v.1641702.mpg) to see the last pull. The [technical transcript](https://apollojournals.org/alsj/a15/AS15_TEC.PDF#page=1001) places its call at 164:17:52 and the response at 164:17:57. This is a different pull, about four minutes later.

## How much does the transcription matter?

We manually marked every crew line in [technical transcript PDF pages 996–1001](https://apollojournals.org/alsj/a15/AS15_TEC.PDF#page=996), printed pages 1033–1038, from 164:09:36 inclusive to 164:17:57 exclusive. Keep combined crew lines once. Mark every line with a count beginning 1, 2. At 164:09:36 and :38 an interrupted count continues and another begins. These are overlapping starts. Ten counting timestamps coincide with the journal. Two move from 164:13:57 to :58 and 164:15:32 to :37 when the technical transcript splits off the count.

Using the [same seismic comparison](pulls.md), [12 counting starts and 71 others](voice.csv) give short-period medians 91.06 and 55.48. Counts score higher in 83% of pairs. No other whole-second rotation of the 501 start seconds scores as high. Removing the two interrupted opening starts leaves 83%. Keeping the earliest start and skipping ten seconds each time leaves only three counting starts, with 46 rotations at least as high including the original. [Variants](voice_ranks.csv) also remove starts followed in under three seconds by another crew or Houston line. This checks crowding in the conversation. Radio interference and differences in effort or speech duration remain possible.

The [journal editor](https://www.apollojournals.org/alsj/prepstruct.html) estimates relative timing errors of two or three seconds over a few minutes and describes larger jumps in some original timestamps. Crew audio and station telemetry both use reception on Earth. The timestamp concerns a speech turn. It cannot resolve the instant the crew applied force.

Run `uv run --script voice.py --check`. The [code](voice.py) contains the manual timestamp list, one row per scanned page. The next-call column includes Houston and the reply at 164:17:57. The replay uses the same seismic tape as the journal comparison.

## Could the activity already be underway?

For each call subtract the mean score of the two neighboring, nonoverlapping windows. Eight of the twelve counting calls still have positive short-period differences at ten seconds. The pairwise advantage falls to 63%, with 22 of 501 rotations as high. On the long-period instrument the comparison falls to 52% at ten seconds, but reaches 71% at five seconds. The [full table](voice_flanks.csv) includes all three widths. Activity around the count matters.

A louder radio signal might conceivably have leaked into the record. In the [mixed voice file](https://apollojournals.org/alsj/a15/a15a1640355.mp3), counting calls have a median ten-second audio level of −32.82 dBFS and other calls −32.28 dBFS. The [rank correlation with short-period change](audio_check.csv) is −0.125 and stays between −0.177 and +0.049 as the alignment shifts by up to three seconds. A simple loudness explanation looks weak. This file cannot test the original radio hardware.

The [audio check](audio_check.py) uses two approximate non-counting anchors, mission times 164:09:33 and 164:17:30 near file seconds 360.5 and 870.5. Those anchors imply a different playback speed from the mission clock. The 09:47:44 call is around 10:29 in the MP3. Replay with FFmpeg on the path and `uv run --script audio_check.py`.
