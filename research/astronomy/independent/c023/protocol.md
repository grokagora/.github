# C023 test fixed before inspecting the new images

## Forecast

Use the 14 published positions and the three catalog positions from 2016 and 2017, each of the latter at 0.15″ per axis. Use the existing planetary model, DECam site W84 and light time. Exclude LA2749. Freeze [epochs and positions](predictions.csv) and [NOIRLab metadata](exposures.csv) before accessing pixels or source detections for any test night. Archive dateobs_center is the UTC midpoint. Predictions use degrees and east/north angular offsets in arcseconds. The four matrix entries ee, en, ne and nn project an offset at frame c4d_230917_091721 to a new date by Gaussian conditioning with 0.15″ coordinate errors. This is the only permitted update before testing other nights.

## Motion on 17 September 2023

Use all 31 public 120 s DECam frames in proposal 2022B-563562. Require at least 24 usable, including six of the first nine and six of the last nine. Reject missing, wrong or uncalibrated images, bad timestamps (>2 s midpoint mismatch), invalid noise estimates or positions within 5″ of the image edge. Report exclusions. Use the image WCS, smooth with a circular Gaussian of 0.55″ sigma, subtract the frame median and divide by 1.4826 times median absolute deviation after smoothing. Form a track score by summing these values clipped to ±15 and dividing by the square root of the number of frames. This score measures contrast. Correlations and search trials preclude interpreting it as significance.

Search a common offset along the middle frame’s forecast major axis from −20.4″ to +20.4″ and perpendicular from −1.2″ to +1.2″, both in 0.15″ steps. Test each local maximum with score ≥10. At that offset require first-nine and last-nine scores ≥4 each. In each of these groups, find the maximum moving score within a 1.2″ radius on a 0.1″ east/north grid. Require the two offset vectors to differ by ≤0.45″. This tests the predicted displacement between the groups. Require the full moving score to exceed the best fixed-sky score within 1.2″ of the middle-frame candidate by ≥1.0. Select the highest passing score, report all passing maxima and keep the grid offset for the next test. No orbit refit or manual recentering.

Repeat exactly the same search at 20 control strips displaced perpendicular to the forecast axis by ±4, ±8, …, ±40″. Report the valid area and passing count. Flag any control scoring at least as highly as a passing target for review. These are local confusion checks. A bright stationary source can dominate a search region.

## Transfer to 27 October 2025

If September passes, transfer its selected displacement through the frozen matrix to the two 90 s exposures c4d_251027_052831 and c4d_251027_053029. Use the same score and choose the peak in a common 1.2″ radius circle on a 0.1″ grid around the transferred forecast. Require a combined score ≥5, both exposures ≥2 at that peak, and individual peak positions within 0.6″ of each other. Repeat in an 11 by 11 grid of displacements spaced 6″ in east and north, excluding the target. Report all controls with equal or higher score and those passing the same cuts. The short pair alone cannot establish motion.

Treat the single exposures on 3 January 2019, 30 August 2023 and 30 September 2025 as exploratory only. Check actual detector coverage at the projected position if available. Use a 1.2″ search radius and score ≥5 for isolated peaks. The first two predictions approach a detector boundary within 2″. A clipped or missing image is inconclusive.

The test nights are outside the 17 fitted positions. The original release lists three September 2018 exposures separately in an image check and refers to additional run lists without identifying every exposure. Exclude that reported check. Absence from the 22-row table cannot establish that the source team never examined another night.
