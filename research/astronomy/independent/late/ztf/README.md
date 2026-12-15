# Screening ZTF images along the C024 forecast

**New sample.** The [later study](motion/README.md) used 561 disjoint exposures. The early prediction and its transfer to later years passed. The fit based only on the later years missed two thresholds.

**Follow-up.** A [paired exchange of sky positions](exchange/README.md) favors motion close to the forecast in 22 pairs from these same images. Both photometric methods beat 80 comparison paths. The 2025 result remains weak when its motion is predicted from the other years.

**The preselected 2024–2025 test failed.** A compact peak appears near the forecast in 2024 and again in 2026. The 2025 stack fell below the required score of 5 and seven comparison tracks scored at least as highly. The [protocol](protocol.md) required both 2024 and 2025 to pass. The 2026 result passes the single-year check but cannot count as a replication under that rule.

| Year | At forecast | Peak | Offset east, north | Controls at least as high | Lowest score dropping one date | Wrong track |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024 | 8.05 | 8.31 | 0.00″, +0.25″ | 0/120 | 7.65 | −0.06 |
| 2025 | 2.21 | 2.28 | +0.50″, +0.50″ | 7/120 | 2.02 | −0.90 |
| 2026 | 6.64 | 6.84 | −0.25″, +0.25″ | 0/120 | 6.54 | +0.66 |

All 192 fixed images were retrieved and verified, with no substitutions. Each of the 363 annual searches had valid combined measurements at all 113 positions in its 1.5″ disk. We shifted the deliberately wrong track by 10″ east or west according to the date. The [annual scores](summary.csv) are contrasts relative to the median and scatter of unsearched control centers. Center scatter was higher in 2025 at 1.41, compared with 1.03 in 2024 and 0.89 in 2026. The scores do not translate directly into Gaussian significance, magnitude or motion measured on individual nights.

The 2024 and 2026 peak offsets differ by 0.25″. This agreement motivates further independent checks. Selecting those two years after seeing the results would change the experiment. Shared foreground structure, a changing prediction error and uncertain sensitivity to a faint moving source all limit interpretation.

![Three annual stacks along the C024 forecast and the control search results](stacks.png)

## Coverage and expected depth

The [public IRSA image API](https://irsa.ipac.caltech.edu/docs/program_interface/ztf_api.html) returned 15,477 quadrant records for six annual boxes covering the trajectory from 1 January 2021 through 15 December 2026. We propagated the [16-position planetary solution](../../nights/forecast.py) to [Palomar I41](https://www.lacc.edu/sites/lacc.edu/files/2022-08/MPC_20170510.pdf#page=16) at each exposure midpoint. ZTF [records the start time](https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr22/ztf_release_notes_dr22.pdf) in OBSJD, so we added half the exposure duration. We tested the four great-circle boundaries of each quadrant and kept the exposure with the greatest inner margin when IDs repeated.

The locked forecast used the 2017 I41 station constants (243.14022°, 0.836325, 0.546877). The [current observatory list](https://vo.imcce.fr/webservices/data/displayIAUObsCodes.php) gives (243.14022°, 0.836322, 0.546875), about 23 m away. Recomputing all 192 selected angles with this update moved the predicted positions by at most 0.00000077″. We kept the locked values.

The [inventory](inventory.csv) contains 981 distinct exposures across 450 UTC dates. Its latest frame is from 16 October 2026. A zero information mask, positive seeing and depth, and at least 45″ of clearance left 779 exposures on 385 dates, including 276 dates with more than one exposure. These are geometric candidates. Detector masks, astrometric errors and local sky structure may still affect the position.

A single night is shallow for a source at r ≈ 22–23. The deepest [one-night sequence](windows.csv) was on 1 September 2024, with eight exposures and an estimated r-equivalent limit of 21.62. The best three-day window, 16–18 September 2026, has nine exposures and reaches 22.05. Within each calendar year we tested windows of 1, 2, 3, 7, 30 and 90 UTC dates starting on a night with data. The result lists the first and last actual observation in the best window of each duration.

We assume g−r = 0.7 and r−i = 0.2 for planning. Subtract 0.7 from the g limit and add 0.2 to the i limit to express them in r. The nominal combined depth for independent sky noise is `1.25 log10(sum(10^(0.8 m)))`, where m is the per-exposure limit. The calculation uses the archive's `maglimit` field. The [pipeline documentation](https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_pipelines_deliverables.pdf#page=91) describes the separate image header MAGLIM as an estimated five-sigma limit from point-source photometry. Neither captures the local background at the expected source. We kept the archive weights fixed and recorded the header values separately.

## Reproduction

The [locked selection](forecast.csv) uses the 64 highest expected sensitivities per year from 2024 through 2026 after increasing the edge margin to 70″. The three groups have 42, 45 and 40 UTC dates, respectively. Their nominal r-equivalent depths are 22.89, 22.84 and 22.97. The [protocol](protocol.md) and forecasts were saved in commit `67aa0fa` before requesting target images.

Run from this directory. The inventory check and the independent arithmetic check read local files. The latter reconstructs all saved center and peak values from the [per-exposure contributions](contributions.csv.gz). Repeating the peak searches needs the 192 anonymous science cutouts, each 140″ across.

```sh
python3.12 -IB audit.py
run_python() {
    uv run --isolated --python 3.12 --with astropy==8.0.3 --with numpy==2.5.5 --with scipy==1.18.1 python -IB "$@"
}
run_python run.py --check
uv run --isolated --python 3.12 --with astropy==8.0.3 --with certifi python -IB fetch.py
run_python measure.py --check
```

Append `--live` to the inventory check to repeat the IRSA metadata queries. Live results can change. The [IRSA cutout service](https://irsa.ipac.caltech.edu/ibe/cutouts.html) intermittently returned HTTP 503 or timed out. We completed the same requests serially with bounded retries, including compressed transport. The image cache lives under `.cutouts/` and stays outside version control. The [frame table](frames.csv) records the filter widths used and the SHA-256 of each cutout's pixel array represented as big-endian float64 in row-major order. We used the metadata seeing in arcseconds divided by the mean projected WCS scale and 2.355. For comparison, the FITS header SEEING is in pixels, converted back to arcseconds in that table. The median absolute difference in seeing was 0.018″. Header MAGLIM exceeded the archive magnitude limit by a median 0.572 mag. The values used for weighting and selection remain those in the locked metadata.

The [track table](tracks.csv) gives offsets in east and north arcseconds relative to each track center. Peak and center scores use the same annual median and scatter. The contribution file stores each frame's clipped score before weighting, at the center and at the selected offset for that track. The [date exclusions](jackknife.csv) remove one UTC date at a time without repeating the search. These checks use the same images and cannot establish a calibrated false-alarm rate.
