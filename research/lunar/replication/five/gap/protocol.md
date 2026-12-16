# A search in the gap between the 1971 and 1974 A74 labels

## Question

Did the repeaters usually called A74, A22, A7 and A6 keep producing detectable waveforms in the early 1970s? In the [expanded catalog](../../../events.csv) the A74 label is absent between 7 July 1971 and 19 September 1974. The number of entries for the other three groups also falls. A gap in labels alone cannot distinguish physical quiescence from a detection or classification problem.

Freeze this plan before new waveform retrieval. Test every day from **29 April 1972 through 14 September 1974 inclusive** (1972-120 through 1974-257). These dates begin after Apollo 16 deployment and end before the earliest cached two-station screening day in the earlier experiments. Keep days with instrument problems and missing records in the coverage counts. No substitutions. This test is specific to the four groups chosen from earlier work. It does not estimate activity across the Moon.

## Search

Reuse the [four families](../offsets.csv) trained on later years and the [two-window rule](../protocol.md). Use Apollo 15 and 16 horizontal channels only. Clock correction, response removal, clipping and training windows are unchanged. Score a whole UTC day at 8 Hz and exclude windows touching marked gaps. Enforce all four signed pair thresholds of 2 and a total absolute score of at least 7. Use the best eligible peak per 30 minutes, pooling families and signs. Rank strongest first. If multiple peaks lie within 30 minutes, greedily keep peaks at least 1,800 seconds from each stronger retained peak. Retain all scores above threshold after this suppression, including catalog overlaps. Do not select by agreement with a tidal model.

For each family keep up to ten strongest peaks over 1,800 seconds from every expanded catalog start and up to ten strongest within 180 seconds of a start with a different or unknown label. For the latter, assign the nearest label and exclude any peak within 1,800 seconds of its own label. Test all same-family labels with a peak within 180 seconds as positive controls, recording all other labeled starts as missed controls. Keep the remaining peaks in a separate table. A missing channel or test is a failure, never replaced by the next peak.

## Independent measurements

Before inspecting follow-up channels publish the selected times, signs and families. At those exact times use the [same independent tests](../followup.py) on Apollo 12 and 14 horizontals and Apollo 12, 15 and 16 verticals. Use horizontal windows 120–600 and 660–1140 seconds and the vertical 120–600 seconds. No lag adjustment. Require a positive signed correlation at each tested station and at least 10,000 valid whole-second shifts using the same fractional timing, excluding ±1,200 seconds. Require the rank fraction (one plus number of shifts at least as high, divided by one plus number of shifts) to be at most **0.05/80** for each of the two groups of measurements. Report all outcomes. These ranks can be dependent and are not discovery probabilities.

For any survivors examine independent catalog windows, comparison against other nests and sensitivity to artifacts. Any extra tests are exploratory. A cross-station waveform match does not establish a new location, a unique physical cause, or priority over other searches.
