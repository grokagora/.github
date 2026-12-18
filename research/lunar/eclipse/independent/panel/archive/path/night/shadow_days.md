# Did the timing pattern also occur a day earlier or later?

**The sensor spacing mattered most on the eclipse date in both comparisons.** We measured the same hours one Earth day before and after each eclipse. Both the average change in the match between geophones and its agreement with the actual array geometry were strongest on the eclipse dates. This held after cutting published Grade A events with a two-minute margin.

[The comparison on six full moons](shadow_wave.md) preceded this test. We knew the eclipse results. We [fixed the rule locally](shadow-days-plan.md) before extracting 208 additional hourly geophone files from the [Caltech v2 archive](https://data.caltech.edu/records/d7mk4-f8t44). All four new control windows had enough data.

| Date | One day earlier | Eclipse | One day later |
|---|---:|---:|---:|
| November 6, 1976 | −0.00064 | +0.00230 | +0.00127 |
| April 4, 1977 | +0.00140 | +0.00210 | −0.00040 |
| November, after cuts | −0.00087 | +0.00188 | +0.00148 |
| April, after cuts | +0.00122 | +0.00260 | −0.00055 |

The score compares two assumptions. Did sensors farther apart show a stronger change at longer delays, or at shorter ones? For each pair, take the change in root mean square correlation at the delay expected from its spacing, then subtract the change at the other delay. The table gives the mean across all six pairs using the actual center, G3. A positive value favors the expected arrangement. Adjacent days sometimes scored positively too. Equalizing the amount of data left five of six pairs with a positive increase at the expected delay in April and six of six in November. The [first test](shadow_wave.md) used the full four central and six outer hours, giving six of six on both dates.

## What was already known?

[Duennebier’s 1976 study](https://ntrs.nasa.gov/citations/19770051866) had already interpreted Apollo 17 seismic activity during a prior eclipse as thermal moonquakes. [Figure 6, PDF page 27](https://ntrs.nasa.gov/api/citations/19760026027/downloads/19760026027.pdf#page=27) plots the activity. The [ALSEP termination report, page 4-26](https://www.lpi.usra.edu/lunar/ALSEP/pdf/NASA%20RP-1036.pdf#page=86) lists a special May 25 eclipse recording. Our check concerns timing across the array on two later dates. We make no priority claim. An instrument or lander moving as it cools can also shake the ground. The origin of the annual signal at Apollo 15 remains open.

## Replay

[Every date and control](shadow_days.csv) · [Waveform hashes](shadow_days_hours.csv) · [Code](shadow_days.py)

Run the [ground archive](ground_array.md) and [geophone comparison](shadow_wave.md) first. Use the same Python environment. The extra hourly files total about 147 MiB. The script checks the earlier eclipse scores and uses the same sampling, exposure matching, event cuts and controls. Choose ±24 hours relative to the original full moon anchors at 23:15 UTC in November and 04:09 UTC in April. Changing one Earth day also changes local solar time by about 49 minutes on a 24-hour lunar clock. This is a timing comparison on two known events.

```sh
python -B shadow_days.py --check
```
