# Fixed-sky subtraction for the C024 DECam fields

This follow-up is retrospective. The [original scores](../README.md), [Gaia centroids](../registration/README.md), [motion fits](../motion/README.md) and [ZTF results](../../late/README.md) are known. We selected these dates because they already looked interesting. We have inspected the footprint metadata of the additional DECam detectors, but have not measured their target pixels. Some reference frames overlap the original test images. No result here changes an earlier decision.

Use [the existing forecast](../predictions.csv) to define the search fields. At each field, use every r-band DECam exposure from the July 2024 visits, the September 2025 i exposure or the October 2025 r exposure as appropriate. For the static sky, use other dates in the same band covering the position by at least 20″ in the NOIRLab inventory. The search covers 52.5°–57.6° RA and 13.75°–16.75° Dec in pointing centers, images of 20–1,800 seconds released by 15 December 2026 and one reduction per exposure, preferring v1. Also check the October position against earlier DECam i observations. Pan-STARRS1 is a separate cross-check, especially for October g, which lacks an off-date DECam g frame.

Calibrate to Gaia DR3 comparison stars excluding the target. Fit a point-spread function from stars and estimate relative sensitivity from stellar fluxes. At each spatial frequency eliminate an arbitrary common sky by weighted least squares. Treat the off-date images as having no moving source in the test patch. Report any exposures lost to registration, calibration, invalid pixels or detector edges. Repeat on a grid of nearby fields every 8″ out to ±56″ in each coordinate, excluding the target. Compare usable controls with the same search and report counts. Field crowding, star motion, image defects, finite sampling and shared pixels prevent assigning a formal false-alarm probability.

## July velocity test

Allow a different center and nonnegative constant flux on each night and a common free velocity. For each center, search ±1.2″ east and north from the forecast at the middle of that night's time span. Search velocities throughout ±6″ per hour per axis. Compare the best combined improvement in weighted squared residuals against a stationary source at its own best positions. A positive diagnostic requires all of

- combined improvement at least 16, with positive improvement on each night
- higher improvement than every usable control, with at least 40 controls
- both fitted centers within 0.75″ of forecast and the velocity vector within 1″ per hour of the mean of the two predicted vectors.

Check the fit at the exact predicted position and rate, repeat without off-date images to test sensitivity to template choice, and assess recovery of injected sources at r = 22.5 and 23 on controls. The unrestricted sky can absorb any stationary light when off-date images are absent. A prediction-centered stack is not a measurement of velocity.

## September and October contrast

For each of the two individual 2025 dates, fit the difference flux at the exact forecast and with a free center in the same ±1.2″ box. For a positive diagnostic require a peak of at least five fitted noise units, within 0.75″ of forecast and higher than every usable comparison peak among at least 40 controls. Report the old and new fluxes at that position, and compare the old-field position with the previously measured centroid. The October g and r pair spans under two minutes. Neither 2025 date can yield a useful velocity, and even a strong difference could be a variable star.
