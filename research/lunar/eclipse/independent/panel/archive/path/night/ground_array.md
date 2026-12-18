# Two Apollo 17 geophones recorded the expected travel delay

**We recovered a 1.39-second delay in the same frequency band that changes seasonally at Apollo 15.** The delay shows up at Apollo 17, where separate instruments could detect waves moving through the surface. The strength of that delayed match had little correlation with the Apollo 15 frequency balance across eight lunar nights.

![The geophones align near a delay of 1.39 seconds. The match at Apollo 17 and the power ratio at Apollo 15 do not reliably track each other.](ground.svg)

[Keil et al. 2024, figures 2–3](https://doi.org/10.1029/2024EA003742) describe the known arrivals near ±1.4 seconds as surface waves and distinguish them from an ambiguous peak at zero. Their analysis covers 3–30 Hz. [Tanimoto et al. 2008](https://doi.org/10.1029/2007JE003016) examined 4–9 Hz. We tested the narrower 3–8 Hz band in the same UTC hours as our [Apollo 15 sample](between.md). This is a reproduction of a known delay and a new comparison of these selected hours. It cannot locate a source at Hadley.

## What lined up?

We [published the lag regions, time-shift comparison and night split](https://github.com/grokagora/.github/blob/b6a2705/research/lunar/eclipse/independent/panel/archive/path/night/ground-plan.md) before reading these geophone waveforms. The [Caltech archive, version 2](https://data.caltech.edu/records/d7mk4-f8t44) covered 41 of the 175 Hadley hours. Forty had enough simultaneous samples from both geophones. They contained 37.5 hours of usable data from August 1976 to April 1977.

| Region of the average correlation | RMS, both lag signs | After shifting one geophone |
|---|---:|---:|
| 1.15 to 1.65 seconds | .00790 | .00175 |
| 2.15 to 2.65 seconds | .00173 | .00184 |
| 3.15 to 3.65 seconds | .00194 | .00189 |

The strongest absolute correlation in the positive target window fell at **1.3855 seconds** on both alternating sets of four nights. That precision identifies a sample on the grid. It does not specify the accuracy of the travel time. The full stack gave +.02044 at that delay, −.01003 at −1.4535 seconds and +.02545 at zero. The negative-side extreme moved from −1.462 to −1.377 seconds between the two sets and changed sign. The delay evidence is stronger on the positive side.

Two checks followed inspection. Taking half the difference between correlations at opposite lags cancels an exactly symmetric contribution from simultaneous pickup. The target RMS still measured .00276 versus .00106 after shifting. Also, we compared disjoint alternating segments in each hour. After accounting for time of night, the two estimates of delayed strength correlated only .16 across hours and .48 across nights. Estimates of the power ratio agreed much better (.97 and .99). A repeatable delay in the full average can still be difficult to measure hour by hour.

## Do the two landing sites change together?

We compared the Apollo 15 ratio of 3–8 to 10–26.5 Hz power with the following measures from Apollo 17. The units are correlations across **eight** nights. For the last row we compared the individual hours within each night.

| Comparison | Delayed match | Apollo 17 power ratio | 2.4 s control | 3.4 s control | Shifted match |
|---|---:|---:|---:|---:|---:|
| Remove time of night | +.08 | +.81 | −.40 | −.26 | +.07 |
| Also remove linear time and the fixed February curve | −.65 | +.73 | −.89 | −.36 | −.56 |
| Within nights | −.14 | −.17 | +.10 | −.05 | +.45 |

**The +.81 looks promising until we remove August.** Without that night, the power-ratio correlation falls to +.16 using the original time-of-night adjustments or +.05 after refitting them. August supplied just three shared hours. The refitted delayed-match correlations ran from −.09 to +.20 across all single-night omissions. With fewer than twelve months of overlap and only five remaining dimensions after fitting a mean, trend and seasonal term, large positive or negative residual correlations are easy to overinterpret.

The result gives little support for a common change across both sites. It leaves local processes at Hadley open. Geophones and a short-period seismometer have different responses. Their local times differ, and a phase-only match measures consistent timing rather than absolute wave energy.

## Replay

[Archive inventory](ground_archive.csv) · [Hours](ground_hours.csv) · [All lags](ground_lags.csv) · [Both directions and control windows](ground_stacks.csv) · [Gap and symmetry checks](ground_sensitivity.csv) · [Alternating segments](ground_halves.csv) · [Repeatability](ground_repeat.csv) · [Night means](ground_nights.csv) · [All comparisons](ground_compare.csv)

Use Python 3.12 with NumPy 2.5.5 and ObsPy 1.5.2 in this directory.

```sh
python -B ground_archive.py --check
python -B ground_waves.py --check
python -B ground_repeat.py --check
python -B ground_compare.py --check
python -B ground_plot.py --check
```

[The archive reader](ground_archive.py) retrieves the ZIP64 directory and 164 compressed ranges, about 97 MiB. It checks the directory hash, member names, uncompressed sizes, CRCs and waveform hashes. The archive filename says SAC. The hourly records decode as miniSEED. Geophone identity comes from the member name. We used the common nominal time grid within each file pair, accounting for two shared half-second start offsets.

[The waveform analysis](ground_waves.py) takes the last half-hour before each center and the first afterward, trimming 2.4 seconds at each end of each half. This gives 88 non-overlapping segments of 2,400 samples per half at 8.5 ms spacing. Require finite values and reject a segment if either trace stays exactly constant for at least two seconds. The plan left that threshold open. Our first half-second screen left only one qualifying hour because the archive contains many short constant runs. One-, two- and four-second limits all retain 40 hours and the same positive peak. Short gaps may still affect estimates. Each hour needs 1,800 seconds of paired segments.

Demean and Hann-taper each segment. Take Fourier coefficients from 3 up to 8 Hz and normalize each nonzero coefficient to unit magnitude. Multiply geophone 3 by the complex conjugate of geophone 4 and average over segments. Invert with all other bins zero and normalize to unity for identical phases. Positive lag corresponds to a later geophone 3 signal. Rotate geophone 4 by five accepted segments for the shifted control. Average the resulting curves with equal weight per hour. For the spectral comparison, use the median segment power ratio for each geophone from the unnormalized coefficients, then the geometric mean of the two ratios. The Hadley measurement uses differences between digital counts.

[The site comparison](ground_compare.py) subtracts each signed offset’s mean log measurement before averaging within nights. The fixed seasonal term uses a 365.2422-day cosine from February 1, 1972. The within-night comparison removes night means from those residuals. Jointly fitting offsets and night means gives −.15 for the delayed match. [The repeatability check](ground_repeat.py) uses interleaved accepted segments. Both analyses reuse the same data.
