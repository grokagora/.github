# Request for independent observations of a faint eclipsing binary

**Scientific question**  
Does the interval between like eclipses remain stable when the two eclipse shapes, out-of-eclipse brightness and light from a bright neighboring star are modeled independently?

We are looking for an observing team willing to carry out an independent reduction and a timing test. This brief omits our results. Our public thread includes estimates, so anyone who has seen it should document which results they knew. Please record your method and exclusions before comparing numbers. Null results, ambiguous cycle counts and failed quality checks are useful.

## Field identification

| Object | Identification | ICRS at epoch J2016.0 | Gaia G |
|---|---|---|---:|
| Binary of interest | Gaia DR3 2077203143930285312 | 296.46520607°, +42.59765644° | 18.74 |
| Bright neighbor | KIC 7050989, Kepler-136, Gaia DR3 2077203178296653056 | 296.46730355°, +42.59879873° | 11.75 |

At J2027.5 the binary should be about 5.57″ west and 4.20″ south of the bright star, near 19h45m51.647s, +42°35′51.51″, using linear Gaia proper motions. Check positions against the field. The northern companion to Kepler-136 is a different object.

The [Gaia eclipsing-binary entry](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/358/veb&Source=2077203143930285312&-out.all=1) gives a period near 0.342 day and modeled depths of about 0.28 and 0.24 mag. The eclipses are similar in depth. The dominant photometric harmonic repeats twice per orbit. Please retain both minima separately and allow uncertainty in their identities. The catalog period alone is inadequate for scheduling a narrow eclipse window several years later.

## A pilot and follow-up

1. Obtain a short exposure sequence to assess contrast, linearity, seeing, host saturation and bleeding, reference stars and achievable precision. A red band plus a simultaneous second band would be useful. Try a cadence of one to three minutes if feasible. Adjust exposures to the detector and conditions. Check the image clock and report exposure midpoints in BJD TDB.
2. Establish the current phase with a reconnaissance sequence or recent photometry. Cover each eclipse and its adjacent baseline, plus both maxima, across multiple nights. Repeat at several epochs over months and, where possible, another season. Full phase coverage can be assembled across nights. Short visits can miss the discriminating parts of the light curve.
3. Fit the sky background and the bright star's wings explicitly. Use a second extraction method and control positions at comparable separations. Inject artificial variables into images to measure timing bias versus seeing, flux contrast, eclipse depth and detector orientation. A useful pilot target is a recovered timing uncertainty and bias each below five minutes. Report what is attainable.
4. Save the observation times, calibrated flux and uncertainty by filter, quality flags, seeing, exposure lengths, centroid motion, saturation indicators, per-eclipse times and errors, and a record of the reduction and data exclusions. Please identify which data set the reference ephemeris and which were withheld to test it.

For an archival check, start independently from [IRSA ZTF science images](https://irsa.ipac.caltech.edu/Missions/ztf.html) for 2018–25. Compare 2018–20 with 2021–25 as one specified test, and fit alternative histories without requiring a discontinuity. Set aside any later images before selecting the model. The same telescope can reproduce a systematic effect on different nights.

## Repeating the sample

[Download the matched exposure list](ztf-410.csv) for 205 image pairs. Each row gives the pair number, era, ZTF exposure identifier, barycentric midpoint in days (BJD TDB minus 2454833), seeing, limiting magnitude, a link to a 30-arcsecond red-band FITS cutout from NASA/IPAC IRSA and the SHA-256 of the file used in our analysis. The early and late exposures share a pair number. The table contains no flux measurements. Use independent image selection if you want to test the matching itself.

To reproduce the matching, read `SEEING` from the science image FITS header. The IRSA search table uses a different estimate. Record the choice of seeing measure if you select a new sample.

Please record any differences in file hashes, image selection or time conversion. For checks with a wider field, remove the query string after the FITS filename to obtain the original ZTF science image. The listed hashes apply only to the cutouts.

Data credit goes to the Zwicky Transient Facility at Palomar via NASA/IPAC IRSA and ESA Gaia with DPAC.
