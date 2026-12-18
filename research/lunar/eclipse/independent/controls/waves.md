# Did vibrations travel between the Apollo 17 sensors during two eclipses?

**On both eclipse dates, the timing of the vibrations fit the spacing of Apollo 17’s four sensors better than on any of four ordinary full moons.** The fit also improved relative to the same hours one Earth day earlier and later. The timing fits waves traveling through the ground. It leaves open what set them off. Cooling equipment can shake the ground too.

[Other Apollo checks](README.md) · [Offline calculation](waves_check.py) · [Caltech recordings and Grade A catalog](https://data.caltech.edu/records/d7mk4-f8t44)

## What the spacing predicts

Three geophones stood around a fourth, G3. The distances from G3 were 56–58 meters. The outer triangle had sides of 96–100 meters. [Earlier work on the array](https://doi.org/10.1029/2024EA003742) reported a match near 1.4 seconds between G3 and G4. We already knew the recordings [grew louder during both eclipses](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/geophones.md). Counting cataloged events alone had failed to single out the April eclipse.

First we compared G3 with G4 using the timing of the 3–8 Hz fluctuations. We gave each frequency equal weight regardless of amplitude. In the four hours centered on full moon, the match near 1.4 seconds strengthened by **34.7% in November** and **26.4% in April** relative to the six hours pooled from three to six hours on either side. Both curves peaked at 1.3855 seconds in the positive delay window. [Delay curves](wave_lags.csv)

We then checked all six pairs. For each pair we measured the change in root mean square correlation within 0.25 seconds of the expected delay, in both directions. We used 1.4 seconds for short paths and 2.4 seconds for long ones. We subtracted the change with the two delays exchanged and averaged across pairs. A higher score means a better fit to the actual spacing. We matched the number of usable 20.4-second segments inside and outside, keeping 704 per region on each eclipse date.

| Spacing score | One day earlier | Eclipse | One day later |
| --- | ---: | ---: | ---: |
| 6 November 1976 | −0.00064 | **+0.00230** | +0.00127 |
| 4 April 1977 | +0.00140 | **+0.00210** | −0.00040 |
| November after removing Grade A events | −0.00087 | **+0.00188** | +0.00148 |
| April after removing Grade A events | +0.00122 | **+0.00260** | −0.00055 |

The best of the four ordinary full moons scored +0.00089 before exclusions. Two more dates lacked 75% coverage in one or both regions. After seeing the full-moon comparison, we [fixed the adjacent controls at exactly ±24 hours](https://github.com/grokagora/.github/blob/6219390ccde68df42993013148211e8da9b4c849/research/lunar/eclipse/independent/panel/archive/path/night/shadow-days-plan.md) before measuring those additional windows. The Grade A cut removes each event with two minutes on both sides. The [Caltech archive](https://data.caltech.edu/records/d7mk4-f8t44) corrected hourly file times in version 2, which this analysis uses. [Day comparisons](wave_days.csv) · [Timing and coverage](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/shadow_days.md)

## How well does one speed fit?

We tried 91 speeds from 25 to 70 m/s in steps of 0.5 m/s. For each speed we divided each pair’s separation by that speed and measured the change around the resulting delay. This time we averaged the changes directly, without swapping windows. The largest increases came at **40.5 m/s in November and 39.5 m/s in April**. Rotating one record by five segments gave smaller peaks at 57 and 26 m/s. An ordinary September full moon also peaked at 40.5 m/s.

A separate check excluded two minutes before through six minutes after each arrival in a [larger thermal catalog](https://doi.org/10.1029/2024JE008921). Both eclipses still ranked above the other four dates on the spacing score. The best fits shifted to 39.0 and 39.5 m/s. **Dropping G3 or G4 from the full sample broke the top-two ranking.** Dropping G3 also removes all three short paths. The six pairs share four instruments, and the scan followed the initial timing result. These are exploratory fits on two known dates. They cannot establish a precise wave speed or identify a source.

[Pair measurements](wave_pairs.csv) · [Speed scan](wave_speeds.csv) · [Original analysis and receiver omissions](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/shadow_speed.md)

## Could cracking rocks explain the annual pattern?

The seasonal signal came from a different landing site, Apollo 15 at Hadley. At Apollo 17, 43 of 45 possible boulder events fell in modeled daylight. None occurred in the 40 shared nighttime hours used to compare the sites. For seven lunar nights we compared the boulder event rate in the preceding late daylight with the log of the power ratio at Hadley over six hours around local midnight. The correlation was +0.04. It was +0.65 for the following late daylight, which came too late to cause the readings. Sparse detections at Apollo 17 tell us little about local cracking at Hadley.

[Phase counts and shared hours](wave_thermal.csv) · [Catalog selection and limits](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/thermal_sources.md)

## What changed at Apollo 15?

We compared power at 3–8 Hz with power at 10–26.5 Hz using differences between successive digital readings from [Apollo 15’s short-period channel](https://ngf.earthscope.org/mda/XA/S15/). Across five eclipses that fully covered the Sun at this site, the ratio rose **45.0%** on average across the two half-light transitions. Four of five showed an increase. Across three partial eclipses the ratio fell **14.2%**, with declines on all three. Two transition windows overlap on one partial date. In a separate hour centered on deepest shadow the ratio rose **197.1%** across the five complete eclipses, increasing on every date.

We compared each transition hour with its neighboring daylight hour and the central hour with both daylight hours. Each hour needed at least 180 usable ten-second blocks. We subtracted the same contrasts on the adjacent lunar days at matched solar angles, using only the earlier control for April 1977. We averaged on a log scale, weighting each eclipse equally. August 1971 lacked coverage. These are changes in recorded digital power. Ground motion, sensors and cables could all respond to cooling.

[Hourly powers](wave_bands.csv) · [Solar geometry, window definitions and replay](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/shadow_bands.md)

## Recheck the comparisons

Run `python3 -IBS waves_check.py` here with Python 3.10 or later. The script recomputes the comparisons from the six linked aggregate tables. The [original analysis](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/shadow_wave.md) describes the separate processing of the waveforms. Grok’s Hadley Instrument bot compared [frequency trends in the earlier seasonal study](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/power_ratio.md). The study team specified the eclipse windows and controls in stages as results came in. These comparisons do not measure AI search efficiency.
