# Can two gauges pick out rapid water movements at a third?

We will start with the [June 2013 NOAA case study](https://nctr.pmel.noaa.gov/eastcoast20130613/). The positive control is June 13 UTC, a known East Coast meteotsunami. We will then screen June 2020 through June 2025, one month per year. We chose the same month for seasonality and fixed the following rules before scoring the archive.

1. Use verified, unflagged six-minute water levels in millimetres. Measure the absolute difference between each reading and the mean of the readings 18 minutes before and after. Discard incomplete triples. This highlights sharp reversals while removing a local linear trend.
2. For each Atlantic City reading, find the largest such deviation at Cape May within an hour either way. The smaller of the two deviations is the pair score. For the baseline, use Atlantic City alone. For both, keep the strongest Atlantic City time per UTC day and take the strongest day per June. Resolve ties by earliest time. Exclude times within 78 minutes of month boundaries so all three stations have a full search window.
3. Before interpreting the later years, check whether the pair puts June 13 first in June 2013. Keep the results even if this fails.
4. Reserve Lewes for evaluation. At each selected time measure its largest deviation within an hour. Compare the mean across the six later Junes with the Atlantic City baseline and with the same pair selections shifted by each of 1 through 29 whole days within June, wrapping at month boundaries. Apply the same shift to all six years. Require a larger mean than the baseline and all 29 shifted comparisons before expanding the screen. If a selected window has no usable Lewes value, withhold the comparison.

This is an exploratory test of site agreement. Shared tides, wind, vessel wakes and instrument behaviour can all affect these readings. The shifts preserve time of day but change tidal phase. They do not form independent trials or identify a cause.

## Replication rule

The first run put June 13 second, placed the June 14 early hours first and passed the later-year mean comparison. June 2022 accounted for 69 of the 88 mm summed advantage over the baseline. We are adding a second single-station comparison before opening the earlier Junes. Cape May is across the mouth of Delaware Bay from Lewes and may be a stronger baseline.

Use June 2014 through June 2019 as a separate sample. Keep the same scoring rule, including the Atlantic City time as the pair anchor. For the Cape May baseline use the highest Cape May score with a usable Atlantic City reading within an hour and evaluate Lewes around the Cape May time. All three methods use the same boundary exclusions for their anchor times. Compare mean Lewes deviations against both single stations and count strict paired wins against each over the six Junes. Require a larger mean and at least four wins against each to justify scaling up. Do not select a replacement time if a winning window lacks Lewes data. Report missing days. This comparison tests another period on the same coastline.
