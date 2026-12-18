# How often did the seismometer quiet down when someone spoke?

**The level question stands out even among the pilot’s 50 radio turns.** The 20 seconds beginning at that call show the largest relative drop in short-period vibration of all 208 eligible speech starts on this page of the journal. But other calls can produce deeper dips if we let every exchange run for a different length.

[Comparison specified before ranking the calls](speech-test.md) · [All timestamps and scores](calls.csv) · [Rank table](speech.csv) · [Original pause comparison](pause.md)

## Give each call the same choices

We took the [journal section covering both visits](https://apollojournals.org/alsj/a15/a15.heatflow2.html) from 16:58:42 to 17:30:16 UTC. It has 50 timed speech starts by the pilot, 71 by the commander and 91 by Houston. We left out a transmission attributed only to the crew. Some starts are continuations of a sentence and many windows overlap.

For each duration, divide the typical short-period change during the window by the smaller of those just before and after it. Use equal lengths for all three intervals. A smaller ratio means a deeper dip. The first exchange lasted 20 seconds to the final description of the mark. The second lasted 36 seconds to the antenna warning. We already knew their scores when we [set this comparison](speech-test.md).

| Rule applied to every speech start | Level question, among pilot calls | Return, among pilot calls | Level question, all speakers | Return, all speakers |
| --- | ---: | ---: | ---: | ---: |
| 20 seconds | 1 / 50 | 19 / 50 | 1 / 208 | 83 / 208 |
| 36 seconds | 6 / 50 | 2 / 50 | 26 / 201 | 4 / 201 |
| Deepest dip over 10–45 seconds | 5 / 50 | 3 / 50 | 17 / 199 | 11 / 199 |
| Median ratio over 10–45 seconds | 4 / 50 | 5 / 50 | 13 / 199 | 23 / 199 |

The two best pilot starts with free duration were eight seconds apart during [a discussion about the flag](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473034). The commander was working with the drill during that part of the conversation. The pilot's best widths during the visits were 18 and 40 seconds. Excluding other starts within 60 seconds of either target leaves each visit third among its 31 eligible pilot starts. A lull in the seismometer alone is a poor way to identify a visit.

## Does the timing of the pair survive?

Keep the 1,067-second separation and slide the two starts together across [Station 8](../../traverse/rover_freeze.md). Let each interval independently choose its deepest dip, and rank the weaker of the two. The actual calls tie for fourth and fifth among 2,857 placements. Using the median over durations gives a tie for 21st and 22nd. Using a fixed 20 seconds for both gives 401st out of 3,007. The return is still quiet in the next 20 seconds, making its first 20 unremarkable.

These tests allow for duration choice, while holding the original pair of calls, separation, instrument, activity measure and search region fixed. The ranks are descriptive. They cannot establish who paused, which object interrupted the light or whether talking had any effect.

## Replay

Run `uv run --script speech.py --check` from this folder. The [script](speech.py) checks the journal page digest, uses the [same frame scores](pause.py) and requires 80% coverage in each window, all three windows within Station 8 and no short-period gain change. Free-duration comparisons require support for every whole-second duration from 10 through 45 seconds. The transcript is timed to the second and was used as printed.
