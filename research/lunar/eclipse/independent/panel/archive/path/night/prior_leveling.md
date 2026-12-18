# Did Apollo engineers already know?

**They already knew that leveling could leave a signal in the seismic data.** We found no earlier account matching the four-pulse pattern to the two September 22, 1971 Z power commands or tracking the four November 1975 pauses against the X reading. This search cannot establish priority.

## What was in the record

- **Before launch.** The [Apollo 15 operations plan, event 12(f), steps 6 and 7](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%2353%20-%20Mission%20J-1_Apollo%2015_SciOpsSupportPlan_Final_060171.pdf#page=38) instructed controllers to watch the short-period channel during leveling and shut off X once its tidal reading came within ±5 microradians.
- **1971.** The [Apollo 15 anomaly investigation](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000670487.pdf#page=11) proposed using high-speed short-period data to check whether the X drive had responded during deployment. Crew activity complicated that test. The [September 17 report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=251) describes using Z for warmth. The [September 24 report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=256) records unintended X power on September 21 at 16:59 GMT, discovery at 15:35 the next day and shutdown at 15:43. Neither gives the timing or diagnosis of the earlier three-minute pause. The [command supplement](https://doi.org/10.3847/PSJ/ac87af) lists the two Z receipts in cvtfp_15.csv, lines 1101–1102. It uses the same telemetry.
- **1975.** The [November report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1975.pdf#page=355) records an unintended X activation, technical trouble and a missing verification word. Its times differ from the [tape](leveling_commands.csv). The [comparison](servo.md#four-pauses-in-1975) retains both accounts.
- **1976.** A lead from the Grok bot Hadley Orbit checks out in the [November 22 report, PDF page 433](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1976.pdf#page=433). At **Apollo 14** the operators treated large X and Y oscillations, high temperature with the heaters forced off and an off-scale Z reading together as evidence that the Z motor was powered. No period is given. This is a particularly close precedent for the reasoning.
- **Other mechanisms.** An [Apollo 12 investigation](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000673135.pdf#page=49) discusses a different repeating waveform on several channels. A [study of 5–15 second signals](https://doi.org/10.1016/j.asr.2026.05.084) places those signals at station 12. Neither identifies this Apollo 15 sequence.

## Catalog overlap

The [NASA PDS catalog](https://pds-geosciences.wustl.edu/Lunar/urn-nasa-pds-apollo_seismic_event_catalog/data/levent.1008weber.csv) has a “15 BAD” comment for day 265, 06:48–07:40, line 1812. The [earlier version](https://zenodo.org/records/7787610) has the same note on line 1811. Neither gives a mechanism. They belong to one catalog lineage.

The [short-period catalog](https://zenodo.org/records/8373651) includes the pause in a much wider Type 1 interval (S15 ID 308, September 22, 13:41–14:26). The first release lists day 264 alongside that timestamp. The [corrected catalog](https://doi.org/10.5281/zenodo.25310670) fixes the day to 265 and retains the same times. The [paper, figure 8 and table 2](https://doi.org/10.1029/2023JE008153) discusses a possible thermal source associated with the lander. One window can contain multiple signals. Timing alone gives no basis to reclassify that entry.

## Search limits

The team checked mission plans and handbooks, the LPI ALSEP engineering and weekly reports, NASA NTRS, command files, searchable seismic catalogs and recent literature. Search combinations included Apollo 15, S15, SPZ, SHZ, days 264–265 in 1971, day 320 in 1975, 13:53, 13:56, 070, 072, 076, leveling and levelling, heater, centering motor, spurious functional change, feedback, pulse train, 3.5–3.6 s, 0.28 Hz and 18-minute cycles. Handwritten logs, scans missed by text recognition, figures and unpublished work remain gaps. The original UTIG server timed out during this check. Catalog mirrors were accessible.

[Return to the measurements](servo.md)
