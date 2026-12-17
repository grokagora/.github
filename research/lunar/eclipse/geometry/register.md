# Where the Sun would appear in an Apollo 15 photograph

The [July 1975 prediction](terrain.csv) places first light at azimuth 94.970° and altitude 7.566° as seen from the Apollo 15 seismic station. The ray intersects a ridge about 25.65 km away, near 26.058° N, 4.568° E. This point lies in the lunar Apennines, in the area the crew informally called the [Swann Range](https://www.usgs.gov/media/images/lunar-mountains-nicknamed-swann-range). The [mission journal’s map and discussion](https://apollojournals.org/alsj/a15/a15BigRockMtn.html) leave individual summit names uncertain. The point is southeast of the published limits for [Mons Hadley](https://planetarynames.wr.usgs.gov/Feature/3983).

The [Apollo Lunar Surface Journal](https://www.apollojournals.org/alsj/a15/images15.html#11055) identifies frame AS15-82-11055 as a view of the Swann Range taken at the ALSEP experiment site during the third surface excursion in 1971. The [904 × 910 scan](https://www.apollojournals.org/alsj/a15/AS15-82-11055.jpg) comes from NASA Johnson Space Center’s original-film scans, with processing credited in the [archive](https://www.apollojournals.org/alsj/a15/images15.html#11047). The photograph predates the modeled dawn by four years.

## Estimating the sightline

[register.py](register.py) takes the first edge brighter than the sky by more than 30 gray levels in each column of a median-filtered scan. It compares this edge with an expanded view of the [regional elevation model](terrain.md), using the available map strip out to 110 km or its edge. We approximate the camera location by the seismic station. We fit camera bearing, pitch, roll and focal length with a centered pinhole model and robust least squares.

The full image informed this exploratory comparison. For a check we refit the camera while omitting columns 430 through 625 around the target. The fitted camera puts the July contact at **x ≈ 528, y ≈ 219** from the upper left in zero-based pixels. The extracted edge there is at y ≈ 218. Median absolute altitude error in radians multiplied by focal length was 0.26 pixel outside the omitted strip and 0.36 pixel inside. Adjacent columns share terrain and image processing.

Moving the assumed camera origin 30 m in each cardinal direction and repeating the registration puts the same station bearing at x = 526.4–529.1 and y = 218.6–219.1 pixels. These offsets illustrate sensitivity. The scan geometry, exact photographer position and map errors limit the precision. The comparison locates a stretch of skyline. It cannot verify the time of sunrise or the cause of an instrument signal.

[All 46 sightlines](sightlines.json) use this same camera fit, with the original 904 by 910 scan. The model puts the first contact in columns 467 through 534 across the 1974–77 dawns. All are in the omitted section. The largest vertical difference between a projected point and the interpolated edge is 0.86 pixel. These are repeated directions on one ridge in one photograph. A small vertical error along a nearly horizontal edge cannot constrain the horizontal coordinate by itself.

Run from this directory after the terrain calculation. The script checks the scan’s SHA-256 digest and uses the same cached elevation strip as the terrain calculation.

~~~sh
uv run register.py --check --offsets
~~~
