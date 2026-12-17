# Morning warming on the Apollo 15 heat-flow cables

A test of 46 [geometric sunrises](../geometry/horizon.csv) at the Apollo 15 seismometer used only the nearby heat-flow time series and the calculated horizon crossings. The geometric time is the solar center crossing the radial horizon. It ignores ridges, equipment shadows and cable response. A warm cable is an indirect marker of sunlight at the experiment.

## Rule and limitations

After inspecting cadence and before measuring the dawns, we specified two checks. In each channel, use consecutive positive unflagged temperatures. Search midpoints from two hours before to 28 hours after geometric dawn. Require at least 80% of that window covered by adjacent intervals no longer than the chosen cap. Require one preceding and one following reading within the cap, with neither a preceding downward step nor a subsequent drop larger than 1 K. Among intervals with at least 0.5 K warming at no less than 5 K/hour, choose the highest rate. Also record the first qualifying interval. Ties go to the earlier midpoint.

**The 15-minute cap gave no usable dawns.** Both channels normally sampled about every 116 minutes in 1974. The separately specified 150-minute cap qualified all 12 dawns with measurements, all in 1974. For each date we averaged the two interval midpoints before summarizing across dates.

* The sharpest qualifying rise came a median 16.59 hours after geometric dawn, with a range of 15.75–17.47 hours. The median gain was 173.6 K.
* The first qualifying rise gave a median delay of 16.05 hours. Its interval differed on three dates.
* The selected intervals span 87–116 minutes. The two cables were sampled in sequence, 45–50 seconds apart. The matching midpoints do not establish minute precision. On April 29 the largest jump followed a 158-minute gap. The continuity condition excluded it, leaving a smaller, later rise.
* The product has no 1975–77 measurements. This analysis does not measure sunlight at the seismic sensor, identify the mechanism of any seismic signal or provide an independent test on later years.

## Sources and replay

Run `python3.12 -IBS cable_dawn.py --cache .` alongside the two original NASA tables. The script checks their SHA-256 digests and creates [one row per sunrise, channel and gap cap](cable_dawn.csv). Empty picks retain the full denominator.

The [PDS bundle](https://doi.org/10.17189/1518441) contains [TC12](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/data/split/a15p1f3_split.tab) and [TC22](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/data/split/a15p2f3_split.tab). The [probe 1 metadata](https://pds.nasa.gov/api/search/1/products/urn:nasa:pds:a15_17_hfe_concatenated:data:a15p1f3_split) and [probe 2 metadata](https://pds.nasa.gov/api/search/1/products/urn:nasa:pds:a15_17_hfe_concatenated:data:a15p2f3_split) describe the times as Earth receipt times. Both records end on December 31, 1974.

The [restoration report, Fig. 3](https://www.hou.usra.edu/meetings/leag2015/pdf/2019.pdf) shows thermocouple measurements in 1975. The [calibrated PDS ARCSAV collection](https://pds.nasa.gov/api/search/1/products/urn:nasa:pds:a15hfe_calibrated_arcsav:data/members?limit=300) contains four gradient bridge products. They measure different sensors. The 1975–77 [restoration overview](https://ntrs.nasa.gov/api/citations/20170002417/downloads/20170002417.pdf) documents instrument problems beginning in March 1976 and final switch-off in January 1977.
