# Did the spacecraft orbiting the Moon see a comparable field?

During the Apollo 15 magnetometer excursion on August 1, 1971, Explorer 35 was independently measuring the field in lunar orbit. Three consecutive sequences of the [Ames magnetometer](https://spdf.gsfc.nasa.gov/pub/data/explorer/explorer35/ames_magnetic_field/5pt12_sec_vectors/SPHE-00616_nmc.html) span 17:08:07 to 17:12:12 UTC. The available measurements show **no comparable sustained field in orbit**.

| Instrument | Available vectors | Median magnitude | Maximum magnitude |
|---|---:|---:|---:|
| Apollo 15, surface | 705 | 9.17 nT | 50.53 nT |
| Explorer 35, orbit | 36 | 4.9 nT | 8.5 nT |

Averaging 17 consecutive Apollo vectors before calculating magnitude approximates the 5.12-second averaging interval listed by the NASA archive. The [instrument paper](https://ntrs.nasa.gov/api/citations/19740020157/downloads/19740020157.pdf#page=18) reports a 6.14-second sampling cadence. This smoothing check cannot replicate the spacecraft filter or its sample times. The strongest complete moving average was **43.95 nT** from 17:09:28.397 to 17:09:33.227, before the first range command. The preceding 106 missing surface vectors were excluded.

The orbital record also shows variability. Its 8.5 nT measurement, position 10 in sequence 571110, was the second highest among 524 readings in sequences tagged during the 17 UTC hour. It falls in the same 82-second sequence as the start of the strong surface signal. The following sequence, tagged 17:09:29, contains ten values of 4.4 to 5.6 nT. Individual positions lack separate time tags, and some are missing. A brief common disturbance remains possible.

This comparison weighs against an extended disturbance of comparable amplitude reaching both instruments. Local lunar crustal fields, spacecraft position, propagation delays, missing readings and different instrument responses limit the inference. The archive has no orbital ephemeris in these records. The comparison cannot identify the astronaut's backpack as the source or exclude a station artifact.

## Reproduction

Run `python3 orbit.py --check` beside `magnetic.csv` from `field.py`. Python 3.10+ and curl are sufficient. The script downloads the [restored tape](https://spdf.gsfc.nasa.gov/pub/data/explorer/explorer35/ames_magnetic_field/5pt12_sec_vectors/dr001035_f00005.phys), verifies its SHA-256 digest and checks `orbit.csv`. The two time columns are consecutive sequence tags. The component columns use geocentric solar ecliptic coordinates. Only vector magnitudes are compared between instruments.

The [original tape manual](https://spdf.gsfc.nasa.gov/pub/data/explorer/explorer35/ames_magnetic_field/5pt12_sec_vectors/imp-e_82-sec-avg-vectors_67-070a-03cdf_DSC_0302.pdf#page=65) specifies January 1 as day **zero**, making August 1 day 212. Page 69 lists DR1035 file 5 as July 29 to August 5, 1971. Pages 70–73 show physical framing and vector layouts. The script checks sequence continuity, vector counts and consistency of reported magnitudes with the rounded components.

Apollo 12 could not supply a confirmed simultaneous surface comparison. The [operations reports](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=139) record a low-temperature loss of output starting July 16 and [valid output observed August 5](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=153). The [public high-cadence tapes](https://spdf.gsfc.nasa.gov/pub/data/apollo/apollo12_alsep/lunar_surface_magnetometer/0.3-sec_magnetic_vectors/) end in 1970.
