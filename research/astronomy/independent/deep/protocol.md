# Blind CFHT test for C024

This plan and [sky positions](predictions.csv) use pointing, time and detector metadata only. No new pixels or catalog sources have been examined. The two test nights are 27 July 2014 and 2 February 2016 UTC. Neither night entered the [twelve-position orbit](../../followup/run.py). We use the same Sun plus planets model, all nine original positions and the three proposed extensions. The T09 observer is a proxy for CFHT on the same summit. The projected separation of the two observatories at this distance is well below 0.001 arcseconds.

## Positions and exclusions

Use the midpoint of each archived exposure. The table gives predicted equatorial coordinates in degrees, formal one-sigma axes in arcseconds and nominal one-based CCD coordinates from the linear tangent-plane header. Freeze a circular search radius of 2.0 arcseconds in 2014 and 0.9 arcseconds in 2016. Omit any science prediction less than 25 pixels inside DATASEC, including 1891054 and 1891057. The static rows give fixed points on the same sky in later images, anchored at the first prediction of the respective night.

## Test and controls

1. Register each image to Gaia DR3 stars, propagating proper motions when available. Exclude the central 8 arcseconds from registration. Fit a robust local affine correction using at least six matches with a median residual at most 0.35 arcseconds. Discard frames that fail or have the corrected center less than 20 pixels from a boundary. Require at least four science and two reference frames per night. State failures explicitly.
2. Smooth sky-subtracted pixels with a Gaussian of 2.5 pixels standard deviation. Divide by the local robust noise estimate, 1.4826 times the median absolute deviation after smoothing. Resample on a 0.2 arcsecond grid in east and north relative to each prediction. Take the median across frames. Use the strongest point within the frozen radius. Require a median score of at least five and at least three individual scores of four or higher at that same offset.
3. Repeat the identical peak search at offsets from −60 to +60 arcseconds in steps of six on each axis. Omit the origin and count only windows entirely on the common footprint. Require at least 60 comparisons and no more than one percent with a score at least as high as the candidate after the same persistence test. Report the counts. Windows share images and provide an empirical comparison only.
4. Reject a persistent sky source if the median aligned reference score reaches four within 0.8 arcseconds of the selected sky position at mid-sequence. Apply this same veto to the shifted controls. The three broad gri images from 2019 differ in band and depth from the 180-second g or r data. A blank reference cannot exclude every faint background source.

Report both nights, including failures. If a night passes these tests it offers positional support. The predicted motion within one sequence is under 0.6 arcseconds. No result here alone establishes a moving-object identification. Keep any later sensitivity analyses separate from these decisions.
