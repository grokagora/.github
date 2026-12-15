# ZTF injection and recovery diagnostic

Freeze this plan before inspecting any ZTF test or comparison pixels for this diagnostic. Use the [original exposure list](../forecast.csv) and [annual measurement protocol](../protocol.md). This is a sensitivity experiment on simulated sources. Never score the target trajectory or adjust anything based on its result.

## Fixed inputs

Use all 16 combinations of east and north displacements −44″, −16″, +16″ and +44″ from the nominal forecast. The closest path is 22.63″ away. Even the nearest edge of a 1.5″ search disk remains over 21″ away. The paths are fixed across years. Use no other locations, replacements, subpixel jitter or trajectory changes.

Test each path with no addition and separately with constant PS1-system r magnitudes 21.5, 22.0, 22.5, 23.0 and 23.5. Assume g−r = 0.7 and r−i = 0.2. Use the band's magnitude and the color named by the FITS PCOLOR keyword. Invert [ZTF photometric calibration, section 10.1](https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_pipelines_deliverables.pdf#page=74) to obtain the source signal in DN.

```text
flux = 10 ** (0.4 * (MAGZP + CLRCOEFF * color - magnitude))
```

Omit a frame from every case, including the blank, if its calibration is missing, unrecognized or nonfinite. Report all omissions. Retain the original exposure selection, weights and planned squared-weight denominator. Add one source at a time to an independent copy of the raw cutout at the WCS-projected path center. Use a circular Gaussian sampled at pixel centers with width seeing / (2.355 × arcseconds per pixel), normalized over the detector array before applying the existing invalid-pixel mask. Do not add photon noise.

## Frozen comparison

Filter the modified data with the original difference of Gaussians and validity rules. Hold each image's original normalization median and robust scatter fixed. Apply the original bilinear interpolation and ±4 clipping. For each year, evaluate the injected path over the same 0.25″ grid within 1.5″ using the original weighting, coverage gates and tie rules. Use the unmodified annual calibration from the original eligible control centers and their unmodified maximum peak. Never recompute that threshold from injections. Require at least 100 valid original controls. A path passes if its eligible rescaled peak reaches 5 and strictly exceeds the largest of those controls.

Report all individual results and counts by year and magnitude including blanks and failed coverage. A blank pass remains visible alongside the injected passes. The unweighted fraction among valid tracks describes these 16 locations only. A pass measures consistency with the annual rule, with no added centroid-distance cut. The test assumes a Gaussian profile, exact constant colors and brightness, nominal motion and an exact photometric calibration. It ignores added shot noise, trailing and variability. Shared sky structure, overlapping filters and repeated locations make these tests dependent. No detection, orbit update or formal completeness limit follows.
