# Predicting eclipses in TESS images from Palomar timing

Freeze [these predictions](predictions.csv) before retrieving TESS fluxes or inspecting any independent time series. This is a follow-up to an exploratory search of ZTF DR24 r-band observations in nested HEALPix cell 1002, order 4. We have checked TESS coverage, coordinates, colors, Gaia flags and some prior catalogs. All three are known to vary in Gaia DR4. The candidates are new eclipse interpretations subject to a wider prior-work check. The unclassified Gaia flag for TIC 233159149 and the SOLARLIKE flags of the other two stars are not classifications as eclipsing binaries.

Each prediction uses a two-eclipse trapezoid fitted to a single ZTF object ID. Evidence from overlapping field IDs in the same survey informed selection. The published ZTF time base is heliocentric MJD. For the test use TESS BTJD = HMJD − 56999.5 + 0.0008, allowing for the approximate UTC to TDB difference and ignoring the few-second Sun-to-barycenter correction.

## Independent measurements

Use MAST TESSCut on the six common sectors 14, 21, 24, 40, 48 and 53. They sample two visits to the northern sky. Request 11 by 11 pixels centered at each listed coordinate. Omit unavailable sectors with a reason. Keep only finite times, valid photometry and QUALITY = 0. Use a fixed 3 by 3 aperture at the central pixel, subtracting nine times the per-cadence median of pixels outside the central 7 by 7. Apply no tuning of the aperture, phase, period or epoch.

For each predicted event, compare the median flux within 0.025 day with the median in two adjacent windows 0.11 to 0.24 day from the center. Require at least two in-event and three usable points on each side outside. The contrast is comparison minus in-event flux in electrons per second. Take the median across events of each type separately. Compare the same two medians to shifts in orbital phase of ±0.05, ±0.055, …, ±0.45 (162 control tracks), applying identical coverage rules.

For an independent recovery require each eclipse type to have at least six usable events across three or more sectors, at least 75% positive event contrasts, a positive median exceeding every corresponding control with sufficient coverage and a contrast at least five times the robust scatter above the control median. Use 1.4826 times median absolute deviation and require at least 140 usable controls per type. Three candidates are tested and all outcomes must be reported. These correlated comparisons do not give a Gaussian significance. A half-period ambiguity can remain if primary and secondary eclipses are indistinguishable and evenly spaced.

Check localization independently by stacking comparison-minus-event images, subtracting each image's outer background, and comparing the central 5 by 5 peak with the target pixel. A peak farther than one pixel in either coordinate requires a blend warning. Report neighbors in the Gaia catalog, even on a passing test. A TESS pixel spans about 21 arcsec, so localization also relies on ZTF resolution and the presence or absence of nearby sources.

Catalog work may continue after locking. Exclude prior eclipsing-binary reports from any novelty statement. Record failed services and catalogs with incomplete coverage. No submission or claim of priority follows from this test.
