# Did anyone already hear the stuck core?

**The 1971 team reported seismic signals during drill operations. We found no earlier account matching the crew’s counted pulls on the stuck core to individual windows on the Apollo 15 seismic tape.** The first statement rules out a broad discovery claim. The second describes the limits of this search.

## The closest passage

The [August 2 ALSEP status report at 12:00 GMT](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=141) states in its Apollo 15 seismic paragraph that “Signals were recorded during drill operations but were largely above the frequency range of the seismometer.”

That report appeared just over two hours after the core came out. The paragraph discusses the second moonwalk's rover traverse and the instrument configuration on the third. The sentence gives no time, hole, motor state or activity within the work. It could encompass extraction. It cannot certify any one pull. We had already cited the same page for the [backpack field](../field.md). Our [frequency test](drill.md) failed to distinguish the powered drill from pauses.

The [August 3 report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=144) covers the third moonwalk and specifically links seismic disturbances to later equipment disposal and removal of the solar wind instrument’s dust covers. Its seismic paragraph does not single out the core.

## What was already public?

| Source | Established before this analysis | Comparison to our question |
|---|---|---|
| [Crew communications](https://apollojournals.org/alsj/a15/a15.eva3prep.html#1601148) | Houston told the crew before the third moonwalk that their movements registered on the seismometer. | They were still inside the lunar module. |
| [Five-day report, PDF p. 8](https://ntrs.nasa.gov/api/citations/19710027951/downloads/19710027951.pdf#page=8) and [p. 12](https://ntrs.nasa.gov/api/citations/19710027951/downloads/19710027951.pdf#page=12) | The seismic section describes rover signals and other crew activity. A separate account describes the two-person lift. | Both observations are in the same report. It gives no matching seismic time for that lift. |
| [Apollo 15 Preliminary Science Report, p. 8-5](https://an.rsl.wustl.edu/apollo/data/a15/station8/pse/docs/pse_psr.pdf#page=5) | Footfalls and rover motion were visible on the short-period instrument. The lunar module itself contributed substantial background. | There are multiple plausible sources during any ten seconds. |
| [January 1972 Time and Motion Study, pp. 57–58](https://ntrs.nasa.gov/api/citations/19730008096/downloads/19730008096.pdf#page=64) | Both crew timelines mark the end of recovery at 164:17:57. | This provides a boundary to [compare recovery to disassembly](stages.md). |
| [Working on the Moon, drilling tasks](https://apollojournals.org/alsj/WOTM/WOTM-Drilling.html#A15DC2), revised May 2025 | The pulling techniques, pauses, failed solo tug and final visible release are described in detail. | The table divides the work into stages. It does not match the counts to the seismogram. |
| [2019 Lunar and Planetary Science Conference, abstract 2492, figure 2](https://www.hou.usra.edu/meetings/lpsc2019/pdf/2492.pdf#page=2) | The August 2 Apollo 15 seismic record was already being analyzed. | The plotted episode is the lunar module liftoff hours later. |

We also checked the [technical](https://apollojournals.org/alsj/a15/AS15_TEC.PDF#page=996) and [public affairs](https://apollojournals.org/alsj/a15/AS15_PAO.PDF#page=796) transcripts, the [surface journal](https://apollojournals.org/alsj/a15/a15.coreextract.html), the [experiment operations catalog](https://www.lpi.usra.edu/lunar/documents/RP-1994-1317.pdf#page=101) and a [passive seismic team final report](https://ntrs.nasa.gov/api/citations/19740011386/downloads/19740011386.pdf). We found no attribution there to the individual counted efforts.

## Catalog checks

In the [expanded event catalog](https://pds-geosciences.wustl.edu/missions/apollo/seismic_event_catalog.htm), the August 1 start is at 20:44 UTC and the first August 2 start is at 12:02. In the [short-period catalog](https://doi.org/10.5281/zenodo.8373651), Apollo 15 rows 32–33 bracket the solo efforts with a gap from 13:18 to 18:33 UTC. Rows 54–55 leave 09:00 to 13:21 on August 2. Those four rows agree across the [two ways of reading dates](../../../../../../replication/five/calendar/README.md). Neither catalog provides a label for the pulls. These catalogs target other events, so the gaps say little about what operators noticed.

## Search scope and limits

On December 18, 2026 we screened NASA technical reports, the Lunar and Planetary Institute archives, mission journals, conference abstracts, public code examples and indexed research. Search terms included Apollo 15, SPZ, PSE, ALSEP, seismogram, astronaut activity, footfalls, drilling, core stem, stuck core, extraction, EVA 3, 164:13:44, 09:47:44 and pse.a15.1.2. The [OpenAlex log](search.csv) gives the exact twelve queries and returned work IDs. These yielded 249 matches including duplicates, or 158 distinct work IDs. We screened titles and inspected plausible sources in detail. We did not read all 158 works in full. To repeat a query, use the terms in the search field of [OpenAlex Works](https://openalex.org/works) or the search parameter at [the works endpoint](https://api.openalex.org/works).

A reading of the report on drill operations may turn up under different terminology, in unindexed plots, on a private operations loop or in an unpublished station log. This is a bounded search. **No claim of priority.**

[Seismic measurements](pulls.md) · [Earlier attempt](solo.md) · [Camera evidence](sight.md) · [Test against prior timelines](stages.md)

## Three attempts to find a counterexample

We asked three Grok bots to look for earlier public matches to a specific pull, including the August 1 solo efforts. Each was asked to search before December 14, 2026 and exclude this project. None returned such an attribution. Their searches overlap. The reports are leads for verification, with no independent measurement or guarantee of coverage.

* **Apollo Open** checked mission reports, console summaries and the experiment archive. It returned the August 2 drill-operations passage above. We cannot tell from that sentence whether it refers only to the drill motor.
* **Apollo Signal** checked the scientific literature, catalogs, conference records and dissertations. [Apollo 15 PSE Anomalies, p. 11](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000670487.pdf#page=11) describes crew motion obscuring pulses from a seismometer leveling motor. A [2026 University of Maryland dissertation](https://drum.lib.umd.edu/items/cd110ba0-e2c9-45d1-b327-8c0d8e7ef812/full) already combines lunar TV and seismograms to investigate crew activity. The abstract describes equipment jettisons and lunar module launches. Full text is restricted and both supplementary tables required authorization when checked. The public abstract cannot exclude a mention in the full study.
* **Apollo Geometry** reported checking X, public projects, code, sonifications and podcasts. Its direct code search was blocked. We could not independently verify exhaustive coverage of X or recordings.

We checked the primary passages above and searched the web separately, including a date-limited pass for December 14–18. We also used GitHub's code search API on December 18. We retained public results from the first page of up to 100 per query. A positive control for `moonquake` returned 100 public files. The following counts are files returned, including copies.

| Query | Public files screened |
|---|---:|
| `"pse.a15.1.2"` | 21 |
| `"pse.a15"` | 79 |
| `"a15.coreextract.html"` | 0 |
| `"164:13:44" "apollo" "seismic"` | 0 |
| `"164:17:52" "apollo" "seismic"` | 0 |
| `"Apollo 15" "core extraction" "seismic"` | 4 |
| `"stuck core" "Apollo 15"` | 2 |
| `"Apollo 15" "drill" "seismometer"` | 100 |

For each query use `GET /search/code` with that text as `q` and `per_page=100`. The 206 results included 169 distinct file contents by Git blob ID. We retrieved all 169, verified their hashes and screened text for extraction times and combinations of pulling, core and seismic terms. The exact tape query included format readers, tests, package listings and import scripts. It also matched longer identifiers. A [NASA safety review, p. 11](https://ntrs.nasa.gov/api/citations/20210021807/downloads/SKC%20Significant%20Incidents%20in%20Extravehicular%20Activity%20revised.pdf#page=11) returned by a stuck-core search describes that injury on Apollo **17**.

The API covers indexed files, results can change, and text screening misses figures, recordings and unlabeled traces. Offline science support logs, console audio and restricted research remain material gaps. The narrow candidate is [time matching and measuring the crew’s counted efforts](match.md). We cannot claim a first detection of drilling, the first reconstruction of astronaut activity from seismograms, or a vibration isolated to the buried shaft.
