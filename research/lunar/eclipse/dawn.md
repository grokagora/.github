# Can vibrations tell the time of sunrise?

The eclipse test also exposes lunar mornings. In the first seven months of 1974 we saw activity concentrated about 6½, 16 and 2 hours after smooth-horizon sunrise at the Apollo 14, 15 and 16 stations respectively. Some peaks occur at quite different times. This motivated two new questions.

**What is already known.** [The Apollo team](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1972.pdf#page=144) already estimated a sunrise from seismometer data. Thermal activity around dawn, effects of equipment and delayed local illumination are established. We have seen historical engineering timing estimates, including a reported late sunrise at Apollo 14. We have seen the solar center calculations, but no terrain model predictions or later sunrise scores when setting this plan.

**Split.** Develop using January 1974 through June 1975. Reserve July 1975 through September 1977 for both tests. Independent geometry defines sunrise as the solar center crossing the radial horizon. It supplies targets, not the actual first photon to reach a piece of equipment. All 1974–77 data are being collected once for the continuous eclipse test. Our earlier full-moon observations were far from the sunrise intervals. An algorithm can be designed and trained on the development period. Publish its exact rules before inspecting later results. Use the same half-hour summaries for both tasks.

## A. Find mornings without dates

For each station separately remove the timestamps and give the detector only its signal and missing-data mask. Train a representation retaining one amplitude bit per half-hour, with a separate validity mask. Select parameters on early data. Compare with full-valued pattern matching and a calendar that gets the last known smooth-horizon sunrise and a fixed 29.53059-day month. For each method and station take the first K alarms, K equal to the duration divided by that month, rounded up. Require 72 hours separation between a detector’s alarms. Allow no knowledge of lunar phase, later labels or geometry to the signal readers. Count one-to-one matches of alarms within one hour of the smooth-horizon time, and separately within three hours. Include missed and spurious events. Publish even stations with substantial gaps. The primary target is at least 75% of later sunrises within one hour at the one-bit setting across all three sites, beating the calendar, with no more than a five percentage point loss to the full-valued template. The test only addresses sunrise. Preliminary sunset signals were less consistent.

## B. Predict which mornings the peak will move

This test supplies the known time of radial dawn. Does the shape of the eastern skyline predict month-to-month changes in the delay better than a clock set to the typical delay? At each site, take the largest half-hour median first-difference energy in the 24 hours after radial sunrise, using bin midpoints. Require at least 36 of the 48 bins with 90 or more valid ten-second blocks and no interpolation across missing bins. Earliest wins ties. Apply exactly the same rule to every sunrise. Report all candidates, including outliers.

Use a separate lunar elevation model generated without seeing seismic timings to predict first direct light at each station. Report the exact geometry and major limitations. Fit additive corrections only in the development interval, separately by site. Compare three predictions for peak time on later dates.

* Radial sunrise plus the median observed early delay in seconds.
* A fixed solar elevation, set by the median early delay times that morning’s rate of solar ascent, converted back to time with the current rate.
* Terrain-predicted first light plus the median early difference between the seismic peak and that prediction.

Use mean absolute error capped at three hours per event to limit the effect of unrelated bursts. Report uncapped errors too. The terrain hypothesis passes only if it beats both alternatives by at least 20% overall, improves on both at two or more stations, and has at least 15 test mornings per station. The observations share lunar cycles. Repeated peaks cannot by themselves identify a source or prove a terrain effect. Do not select map resolution, profile, height or correction against the later observations.
