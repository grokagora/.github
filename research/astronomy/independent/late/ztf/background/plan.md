# Check the role of stationary sky sources

The 2024 annual score of 8.307 was known before this additional check. This diagnostic cannot change the [annual rules](../protocol.md). We have not inspected the 2025 or 2026 annual results.

Query the PS1 DR2 stack catalog for all 192 forecast locations and the 120 shifted paths per exposure. Use each stack source's sky coordinates, no brightness cut and a 3″ radius around each nominal position. Omit a contribution when its position has a catalog neighbor inside that radius. Require at least 32 remaining exposures, half the planned sum of squared weights and 100 usable comparison paths. Report insufficient coverage if any requirement fails. Missing catalog fields cannot count as clear.

Use the original per-frame weights and clipped scores at **zero** local offset. Recompute the weighted combination with the remaining weights and normalize it with the median and 1.4826 times median absolute deviation of the surviving controls. Report how many control centers are as strong and the change in nominal target score. No search for a new offset. A catalog match is a possible source of contamination. Faint or moving foreground sources can escape this comparison.
