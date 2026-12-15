# Can shallow images support a trajectory across many nights?

**Both tracks met the fixed screening rule.** Combining weak measurements across Pan-STARRS 1 visits placed each predicted path ahead of all 40 nearby alternatives. On its own this test provides evidence of recurring signal along a trajectory. It does not supply an independently measured position on every night.

![Mean filtered sky around each path, compared with nearby tracks](signal.png)

| Candidate | Cutouts | Used at the best shift | Nights used | Best shift | Score | Best control | Nights above two |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C023 | 90 | 43 | 22 | −0.4 | 1.612 | 0.666 | 7 |
| C024 | 73 | 33 | 14 | −0.5 | 1.790 | 0.782 | 6 |

The figure shows a 10″ square on the sky, centered on each adjusted prediction. We averaged the filtered measurements within each night and then across nights. Crosshairs mark the tested coordinates. Each dot below represents the maximum of one search. Nearby tracks often overlap and share pixels, so their ranks cannot be converted into a false-alarm probability.

## Why revisit these frames?

The [OpenRSI release](https://huggingface.co/datasets?search=decam-tno-candidates) describes Pan-STARRS as too shallow for single-visit recovery in each candidate’s `evidence/other_archives.json` at revision `8a4843a7ce89b6bf69aca327899eda2b490d9e92`. The archive contains many visits. A weak source that moves predictably can still leave a measurable signal when we combine them.

We sampled the fitted paths at four-day intervals between MJD 55000 and 57250. We queried [PS1 DR2 single-epoch warps](https://outerspace.stsci.edu/pages/viewpage.action?navigatingVersions=true&pageId=398524447) near those points, then queried again at the approximate positions for individual exposure times. We retained one unflagged file per timestamp in g, r, i and z. This is a sample of the archive. A file can overlap a skycell yet have blank pixels at the predicted position. We publish the exact [manifest](warps.csv) and [predictions](predictions.csv).

The [test plan](protocol.md) and forecasts were saved in revision `0f8976c` before downloading the first cutout. At each epoch the shift unit is the formal standard deviation along the major axis of the forecast ellipse. The shared parameter lets the absolute displacement vary with time. The score is a clipped mean of local contrasts measured in units of robust sky scatter. A value of 1.6 does not represent a detection significance of 1.6 standard deviations.

We use a 0.25″ pixel scale and a narrow minus broad Gaussian filter. We omit pixels with less than 95% or 80% weighted coverage in the narrow or broad kernel respectively. Images require at least 10% finite pixels and 10,000 valid filtered pixels. [Per-night results](nights.csv) and [all comparison maxima](tracks.csv) show the differing coverage.

## How much depends on the selected shift?

The filename times were initially treated as TAI. The FITS headers explicitly use TAI and most filename values instead approximate UTC starts. We repeated the search at the header midpoints, moving predictions by at most 0.063″. Then we split the nights with any usable central coverage into alternating groups by date. Each group chose a shift for the other, using the same fractional coverage rule with a minimum of four nights per half. [Both diagnostics](sensitivity.csv) retained the ranking. The split scores were 1.634 and 1.804 versus strongest control scores of 0.390 and 0.739. We chose these diagnostics after seeing the primary result.

## Could fixed stars explain it?

The [second protocol](comparison.md) uses the 13 strongest nights. We selected [104 comparison cutouts](references.csv) before measuring their pixels. Each field had three to seven usable comparison nights. None met the repeat-source rule. For all nine nights with multiple usable images, putting the coordinates in reverse time order lowered the score. That last result is conditional on choosing nights with high forward scores. [Comparisons](comparisons.csv) include the size of the motion, which was sometimes smaller than the image blur.

Separately, at the [exploratory September 2025 C023 peak](../c023/README.md), the [fixed-sky PS1 stacks](static.csv) gave a maximum i-band score of 0.23 within 1″. A much stronger source near the edge of a 5″ window makes contamination worth checking. This test cannot confirm the single-frame peak.

## Reproduce

Use the [shared environment](../README.md) and run from this directory. The raw images need roughly 190 MB in a writable cache. The first command is offline. The next two fetch missing cutouts from MAST. The last command retrieves five linear-flux stack cutouts. Different WCS library versions may change the last decimal.

```sh
cache=$(mktemp -d)
python -IB plan.py --check
python -IB measure.py "$cache/raw" --fetch --check
python -IB compare.py "$cache" --fetch --check
python -IB sensitivity.py "$cache/raw" --check
python -IB plot.py "$cache/raw"
python -IB static.py --check
```

These are derived measurements from the Pan-STARRS1 Surveys and the PS1 public science archive at MAST. See [the archive and its contributing institutions](https://outerspace.stsci.edu/pages/viewpage.action?pageId=392364144).
