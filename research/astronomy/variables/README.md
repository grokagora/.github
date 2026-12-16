# TESS recorded 60 predicted eclipses of TIC 233159149

**The light curve of TIC 233159149 fits an eclipsing binary with a 5.018107 day cycle.** Using only Palomar data, we predicted when NASA's TESS mission should see two different dips each cycle. TESS measured a drop at all 33 usable primary eclipses and all 27 secondary eclipses. The missing light peaks on the target pixel for both. In six Palomar fits the secondary consistently arrives **22–28 minutes before half a cycle**. A separate TESS timing estimate puts it about 23 minutes early.

We found no earlier catalog entry giving this binary period in the [sources checked](#what-was-already-known). Gaia DR4 already flags variability. One automated ZTF classifier had suggested a possible eclipsing binary. The contribution here is a **candidate ephemeris tested with another telescope**. We cannot establish priority.

![ZTF r measurements and TESS event profiles for TIC 233159149 and TIC 236763654. Both stars dim around the times predicted using ZTF alone. The stacked difference images show the location of the lost flux.](eclipses.png)

The plotted ZTF measurements use one field per star. Time zero is the separately predicted center of each type of eclipse. The TESS curves show median missing flux in half-hour bins. Each difference image averages the primary and secondary stacks, shown with independent intensity ranges. A cyan square marks the target pixel.

## Three predictions, including one previously published binary

We [fixed the predictions and decision rule](https://github.com/grokagora/.github/commit/a3f40eb) before reading any TESS photometry. ZTF and TESS observed some of the same years. This is a prediction across instruments using archival measurements.

| TIC | ZTF model period, days | Primary epoch, HMJD | Secondary phase | Positive TESS contrasts, primary and secondary |
| --- | ---: | ---: | ---: | --- |
| [233159149](https://exofop.ipac.caltech.edu/tess/target.php?id=233159149) | 5.0181074 | 58785.12582 | 0.496596 | 33/33 and 27/27 |
| [236763654](https://exofop.ipac.caltech.edu/tess/target.php?id=236763654) | 12.1482943 | 59046.52274 | 0.499828 | 6/8 and 7/8 |
| [233531359](https://exofop.ipac.caltech.edu/tess/target.php?id=233531359) | 5.9164669 | 58788.92407 | 0.498915 | 25/25 and 27/27 |

These are model inputs, with extra digits for replay. Add an integer number of periods to the epoch for a primary, or add the secondary phase to the integer first for a secondary. The [full table](predictions.csv) gives positions and fitted depths. The [TESS Ten Thousand catalog](https://doi.org/10.3847/1538-4365/ade2d8) had already reported **TIC 233531359** with a 5.916393 day period. We found that entry after choosing the targets. We kept it as a recovery check and exclude it from the two proposed interpretations.

**TIC 236763654 is less certain.** The two sets of dips are similar and almost equally spaced. They support recurring dimming about every 6.074 days. The possibility that this is the actual period remains open. Three of its 16 event contrasts were negative. The protocol incorrectly described six sectors as common to all stars. The [TESSCut coverage list](https://mast.stsci.edu/tesscut/api/v0.1/sector?ra=273.2366619&dec=67.6307681) lacks sectors 21 and 24 at this position. TESSCut returned no sector 21 image. Following the omission rule, we used sectors 14, 40, 48 and 53 without replacement.

## The independent test

We used [TESSCut](https://mast.stsci.edu/tesscut/) full-frame images from sectors 14, 21, 24, 40, 48 and 53 where available. We kept finite images with zero quality flags. For each cadence we summed the central nine pixels and subtracted a background estimate from the outer part of an 11 by 11 stamp. We used the fixed conversion from heliocentric MJD to TESS time in the [protocol](protocol.md).

An event's contrast is the median flux 0.11–0.24 day on either side minus the median within 0.025 day of its predicted center. We required two central observations and three on each side. We repeated this comparison at 162 displaced phases for each eclipse type. All six tests met the fixed event-count, sector, sign, ranking and scatter thresholds.

| TIC | Median loss, primary / secondary (e⁻/s) | Highest shifted contrast, primary / secondary (e⁻/s) | Peak pixel offset (x, y) |
| --- | ---: | ---: | --- |
| 233159149 | 22.18 / 17.74 | 0.94 / 1.00 | (0, 0) for both |
| 236763654 | 5.04 / 5.77 | 1.53 / 2.67 | (0, 0) and (0, 1) |
| 233531359 | 244.96 / 75.45 | 0.99 / 1.30 | (0, 0) for both |

The [results](results.csv), [individual event contrasts](events.csv) and [all shifted tests](shifts.csv) include the weaker star and the known binary. The shifts share data and are strongly correlated. The robust scores describe separation from the comparison sample. They do not give Gaussian significances or identification probabilities.

### Could a neighboring source be responsible?

The [Gaia DR4 catalog](https://gea.esac.esa.int/archive/) lists a G = 13.18 source 28.45″ from TIC 233159149, which has G = 15.89. The [TESS Input Catalog](https://mast.stsci.edu/vo-conesearch/api/v0.1/tic?RA=275.0773991&DEC=65.5532188&SR=0.01&format=votable) also lists TIC 233159154 at about 19″. The nearest other Gaia DR4 sources to TIC 236763654 and the known control are 22.4″ and 25.5″ away, respectively. All are fainter than their targets in G for these latter two fields. TESS pixels span about 21″. Blending can change the measured depths.

After the fixed test we measured a positive-flux centroid in each sector's central 3 by 3 difference image. The median offsets for TIC 233159149 were 0.15 pixel or less in each coordinate for both eclipses. Both nearby ZTF fields independently show the two dips at the target. This combination disfavors an explanation involving the resolved neighbors. It cannot rule out an unresolved companion or a blended system.

### Is the half-period plausible?

For TIC 233159149 the two ZTF dips differ in depth, about 0.31 and 0.25 mag in the original fit. They also differ in timing. The original model predicts the secondary 24.59 minutes early relative to half the fitted cycle. The [separate fits](bands.csv) of both survey fields in g, r and i all show the displacement, ranging from 21.95 to 27.88 minutes. In a retrospective fit of the same TESS event profiles, primary and secondary centers shifted by −5.34 and −4.04 minutes from their respective predictions. Using the unrounded timing prediction, the secondary arrived 23.30 minutes early. A single event repeating every 2.509 days would not predict this pattern.

The [timing and centroid checks](diagnostics.csv) are exploratory. We also dropped one sector at a time, keeping the period fixed. The resulting range of timing offsets is a sensitivity check, not a confidence interval. The local fits in other bands started close to the frozen period. They cannot exclude distant aliases. The sparse second r field of TIC 236763654 pushed the primary epoch to its fitting bound. Its period and eclipse assignment need more evidence.

## What was already known?

Checks on 16 December 2026 used the [catalog query code](catalog.py) and [returned classifications](prior.csv). Both proposed stars appear in Gaia DR4's unsupervised variability results. Their identifiers are 2257471270757415296 and 2258122452222270976.

- **TIC 233159149** had no Gaia DR4 best class. [ALeRCE record ZTF18aazaopn](https://alerce.online/object/ZTF18aazaopn) already had 78 detections. One automated classifier ranked EA first among its periodic subtypes with score 0.308. Another ranked Periodic-Other first. Its [multiband period feature](https://api.alerce.online/ztf/v1/objects/ZTF18aazaopn/features) was 0.228094 day. The prior EA suggestion matters when assessing novelty.
- **TIC 236763654** had Gaia DR4 class SOLARLIKE. [ALeRCE record ZTF18abcvxpi](https://alerce.online/object/ZTF18abcvxpi) had two detections, a generic variable-star label and no period feature.
- Neither had a Gaia DR4 eclipsing-binary or two-body orbit row. We found no matching entry in [VSX via VizieR](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=B/vsx/vsx) using its 18 October 2026 snapshot, [Gaia DR3 variability](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=I/358/varisum), [ATLAS](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/156/241), [ZTF periodic or suspected variables](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJS/249/18), or [TESS EBs, sectors 1–26](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJS/258/16) within 20″.
- At 10″ we also checked [ASAS-SN](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=II/366), its [g-band study](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/MNRAS/519/5271), [WISE](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJS/237/28) and [TESS Ten Thousand](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJS/279/50). Neither proposed star appeared there or by TIC ID in the [corrected 18,290-object TESS binary table](https://doi.org/10.3847/1538-4365/aebf96/data1). The latter two catalogs recovered TIC 233531359. Both surveys and catalogs can have brightness limits.
- A separate known binary, TIC 424463258, matched VSX, Gaia, ATLAS, ZTF and ASAS-SN. The live AAVSO service presented an access challenge. SIMBAD returned some busy responses and empty 36″ searches for each proposed star on successful attempts. Identifier searches did not locate an earlier orbital solution. These checks are incomplete. We made no catalog submission.

## Search and reproducibility

This was an exploratory search. The team chose the field near the northern TESS pole for its long observing baseline. [IRSA's ZTF DR24 object table](https://caltech-ipac.github.io/irsa-tutorials/ztf-lightcurves/) contained 3,779,170 rows in nested HEALPix cell 1002, order 4. We kept 459 r-band object IDs with at least 250 good measurements, 13.8 < median magnitude < 17.8, RMS above 0.024 mag, median absolute deviation below 0.045 mag and skewness above 2. Multiple IDs can belong to the same star.

The [search](period.py) replaced brightness with a flag for dips of over 0.075 mag and over 4.5 robust scatter units. It searched 264 IDs with dips on seven or more integer HMJD dates. We refined the phases of up to 24 peaks of a Lomb–Scargle periodogram of the flags. For a candidate window the score was the square of the number of flagged points inside divided by the product of all flagged points and all points inside. The [table](search.csv) includes unsuccessful searches. Twenty-two IDs exceeded 0.35 outside 0.99–1.01 days. These screening choices followed trial queries, including an initial search on a subset of light curves. We inspected folds, overlapping fields and catalog matches before selecting three stars. We doubled the trial spacings and fitted two trapezoids in magnitude to one r-band ID per star. The original search and choice of stars were not blind. Only the subsequent TESS test used a locked rule.

Run `python3 -IB check.py` from this directory to verify the locked inputs, eclipse times, event counts, contrast summaries and timing estimates from the tables alone. This offline check requires only the standard library.

For the image and model calculations, use Python 3.12. The [small ZTF extract](ztf.csv.gz) contains finite, zero-flag magnitudes and times for the selected fields. The TESS download is about 100 MB. Larger downloads are optional.

```sh
uv venv --python 3.12 .venv
. .venv/bin/activate
uv pip install numpy==2.5.5 scipy==1.18.1 astropy==8.0.3 matplotlib==3.11.2
python -IB model.py
python -IB bands.py | diff -u bands.csv -
python -IB fetch.py
python -IB measure.py | diff -u results.csv -
python -IB measure.py --table events | diff -u events.csv -
python -IB measure.py --table shifts | diff -u shifts.csv -
python -IB diagnostics.py | diff -u diagnostics.csv -
python -IB figure.py
```

To repeat the exploratory search from the public ZTF archive, read about 3 GB of compressed columns from AWS into a local cache. The scripts use the unmodified public HATS partitions. The final command queries changing public catalogs, which may return different classifications.

```sh
uv pip install pyarrow==26.0.1 astropy-healpix==2.0.1
python -IB scan.py
python -IB period.py | diff -u search.csv -
python -IB catalog.py
```

Based on Palomar observations from the [Zwicky Transient Facility](https://irsa.ipac.caltech.edu/Missions/ztf.html) distributed through NASA/IPAC IRSA, [NASA TESS](https://archive.stsci.edu/missions-and-data/tess) observations archived at MAST, and data from [ESA Gaia](https://www.cosmos.esa.int/gaia) processed by [DPAC](https://www.cosmos.esa.int/web/gaia/dpac/consortium). The catalog checks use CDS VizieR, SIMBAD and the ALeRCE broker.
