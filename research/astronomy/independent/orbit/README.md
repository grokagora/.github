# A Neptune resonance test and a search for catalog identities

**C023's fitted orbit shows sustained 3:2 libration with Neptune.** In the nominal integration, the angle oscillates around 180° and stays between 80.6° and 279.8° for 10 million years. The C024 angle tested for the 3:1 resonance circulates through the full range. We found no matching designation in our orbit search. These are separate results. Neither identifies a new object.

![In the first 100,000 modeled years, C023's resonant angle oscillates through about five cycles while C024's wraps repeatedly through 360 degrees. Histograms at right show full-run angular coverage.](angles.png)

## How sensitive is the result to the orbit?

We used the [17-position C023 fit](../trajectory.py) and the [16-position C024 fit](../nights/forecast.py) fixed in the [protocol](protocol.md) at commit `98ad3c3`. Both build on [OpenRSI Astronomy](https://ale-astronomy.org/blog/old-light-new-worlds/) observations. We also refitted only the original 14 and nine positions. None of the later tests entered these fits.

For the exterior 3:q resonance, we sampled the angle 3λ − qλₙ − (3−q)ϖ every 100 Julian years, with q = 2 for C023 and q = 1 for C024. Here λ and λₙ are the mean longitudes of the test particle and Neptune, and ϖ is the particle's longitude of perihelion. The osculating angles refer to the central mass and the J2000 ecliptic. We required an unvisited arc larger than 30° in the full interval and in each tenth of the run. The absolute net winding had to stay below one turn in each tenth.

| 10 Myr integration | C023 largest unvisited arc | C024 largest unvisited arc |
| --- | ---: | ---: |
| Nominal, 0.5 yr step | 160.854° | 0.045° |
| Lower semimajor axis | 174.118° | 0.041° |
| Higher semimajor axis | 147.928° | 0.035° |
| Original measurements only | 176.412° | 0.040° |
| Nominal, 0.25 yr step | 160.487° | 0.039° |

All five C023 runs passed. Even the largest absolute net winding in a million-year block was only 0.535 turn. Each C024 run had a block with over 216 turns. The [first 1 Myr run](dynamics.csv) gave the same decisions. We then extended the check to [10 Myr](long.csv). The figure uses the nominal 0.5 yr integrations.

We used REBOUND's [WHFast integrator](https://rebound.readthedocs.io/en/latest/integrators/) with the four giant planets, one central mass at the barycenter of the Sun and inner planets including the Moon, and massless test particles. Initial states come from [DE440s](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/) at the fit epochs and masses from the [existing force model](../../orbit/run.py). For the weighted residual Jacobian J, put C = (JᵀJ)⁻¹ and let g be the gradient of heliocentric semimajor axis. We displaced the fitted state by ±3 Cg / √(gᵀCg). The initial axes in the CSV files are barycentric.

The two formal variants probe one direction in the fit uncertainty. They cannot capture misidentified images, correlated errors or the full range of possible orbits. This is a conditional test of one angle per candidate. More extensive studies such as the [OSSOS resonance analysis](https://doi.org/10.3847/0004-6256/152/1/23) test a wider set of angles. In particular we cannot exclude other resonances for C024.

## Could either candidate already have a designation?

We checked all **8,628 elliptic orbits with perihelion at least 10 au** in the [JPL small-body database query](https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html) of **15 December 2026**. For each orbit we computed the geocentric direction at the first and last published positions of each candidate. A two-body calculation within 2° at either epoch triggered a planetary integration at every published time, correcting for the observatory and light travel. We then reversed the comparison, predicting the candidate at the actual times and observatories of each shortlisted object's [Minor Planet Center measurements](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/).

| Target | Orbits retained | Closest median distance on released dates | MPC positions outside fit dates | Closest of those positions |
| --- | ---: | --- | ---: | --- |
| C023 | 21 | 1,090.36″ · 2011 UU411 | 773 | 266.62″ · 2011 UZ411 |
| C024 | 7 | 2,663.53″ · 2011 UH411 | 639 | 167.23″ · 524747 |

No nominal orbit met the 2″ median requirement. None of the 1,412 archived positions met the 3″ check. The [orbital comparison](catalog.csv) and [observation comparison](archive.csv) include every shortlisted object. An uncertain orbit can miss the initial cone, and the query excludes other perihelia, unbound solutions and unlisted objects. The result cannot establish an absence of earlier observations or priority.

**Controls.** The same procedure recovered [2010 WD81](https://minorplanetcenter.net/mpec/K26/K26XG2.html) on 3 December 2014 with a median distance of 0.236″. Its nominal orbit agreed within 3″ at 23 of 28 MPC positions on other dates. The five misses were all from C57. These positions may have contributed to JPL's orbit, so this is a check of the calculation. The [MPC identifier lookup](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/wamo/) returned no record for `DBT004 W84` or `DBT010 W84`. Project labels may differ from submitted identifiers. It returned two isolated measurements for `LA2749 G37`, the [previously known control](../itf/README.md). Both agree with C023 within 0.05″.

## Repeat the calculations

Use the [shared Python 3.12 environment](../README.md#reproduce-the-results) including Matplotlib, and add REBOUND and jplephem. From this directory, the first command below installs into that activated environment. The second caches the 31 MB DE440s file and checks its SHA-256. All other inputs are local.

```sh
uv pip install rebound==4.4.11 jplephem==2.23
python -IB fetch.py
python -IB catalog.py | diff -u catalog.csv -
python -IB archive.py | diff -u archive.csv -
python -IB dynamics.py | diff -u dynamics.csv -
python -IB dynamics.py --myr 10 > .raw/long.csv
python -IB figure.py
```

The long integration writes samples to `.raw/`. Floating-point differences can accumulate over these timescales. Compare the confinement flags, gaps and windings with [long.csv](long.csv) before interpreting differences in the last digits.

Both catalog inputs were frozen on **15 December 2026**.

- [sbdb.json.gz](sbdb.json.gz) caches the numeric and designation fields from NASA/JPL's [SBDB Query API](https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html) under its [API use policy](https://ssd-api.jpl.nasa.gov/doc/). The query used `full-prec=1`, `sb-cdata={"AND":["q|GE|10","e|LT|1"]}` and the response's exact `fields` array. The uncompressed SHA-256 is `6b24398af5b1931c2aa288a00d81998ad6f3db66336e768de3a0b5d1dd8a48dd`. One circular orbit, 2002 PD153, had a blank mean anomaly. Its time of perihelion equals its element epoch, so we used zero.
- [mpc.json.gz](mpc.json.gz) contains the [MPC's public astrometry](https://docs.minorplanetcenter.net/mpc-ops-docs/faqs/) in OBS80 format for the 30 designations in the orbital comparison, the relevant [observatory coordinates](https://minorplanetcenter.net/iau/lists/ObsCodes.html), and the three identifier lookup outcomes. Spacecraft continuation lines give geocentric offsets in kilometres. The comparison counts each measurement once.
