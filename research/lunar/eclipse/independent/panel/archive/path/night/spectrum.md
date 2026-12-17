# Could a single repeating signal explain the annual variation?

The largest spectral bin was at **4.96875 nominal Hz in 59 of 76 nights**, exactly three cycles per 32 sample slots on our frequency grid. Another five nights peaked at four cycles per 32 slots. The missing-sample pattern also repeats every 32 slots. The annual association survived removal of any waveform that repeated at that interval within each block.

| Interval | Original r | Remove repeating waveform | Also reject blocks with jumps over 8 | Also reject jumps over 2 instead |
|---|---:|---:|---:|---:|
| First 9 nights | .725 | .723 | .728 | .691 |
| Development, 33 | .547 | .567 | .543 | .523 |
| Later, 34 | .671 | .672 | .551 | .517 |

These exploratory checks retain the same 76 dates. Each correlation pairs the February cosine with the logarithm of the nightly statistic. They limit explanations confined to a narrow periodic line. They cannot distinguish broadband electronic noise from ground motion. The instrument's [displacement response peaks near 8 Hz](https://iopscience.iop.org/article/10.3847/PSJ/ac87af). Frequencies use the archive's nominal 53 Hz rate. A peak in a bin need not come from an oscillator exactly at its center.

## Some late nights are sensitive to unusually large steps

On December 21, 1976, 651 of 2,024 regular blocks contained at least one jump of 64 counts or more. On March 19, 1977, 509 of 1,999 did. Rejecting blocks with any jump over eight reduced the 512-difference RMS summary from 0.690 to 0.550 and from 0.727 to 0.645 respectively. Such steps could include telemetry errors or actual transients.

The January–March vs preceding August–October comparison stays positive in the first five years after both controls. In the last year it changes from +0.13% to −1.44%. The original 1,080-block floor applies before these extra exclusions. Applying it again to the filtered blocks drops February 1977 alone (1,048 remaining), making the last comparison +3.12% and the later correlation .633. **The final pair is inconclusive.**

## How the check works

Start with the exact native 530-sample block and valid adjacent-pair rules. Require a repeating mask with 28 readings and 24 valid differences per 32 slots. On the first 512 difference slots in each block, subtract the mean of each slot over 16 repeats. A constant phase-locked pattern cancels. Masked slots never enter the 384-pair mean square. Report the square root of the nightly median block mean square. Merely restricting to these regular 512-slot stretches gives .725, .547 and .669, close to the originals.

A separate spectrum uses all 529 difference slots in regular blocks with no jumps above eight counts. At each lag divide the sum of products by its count of observed pairs. Apply a half-cosine taper from lag zero to 256, then take the real symmetric Fourier transform. This yields smoothed power per bin, integrating to the pooled mean square of valid differences. Small negative bins are possible and retained. This auxiliary statistic weights blocks differently from the published median.

Regress each bin's nightly power on the fixed cosine with an intercept. In the three intervals respectively, **96%, 92% and 79%** of the summed signed regression slope lies between 3 and 8 nominal Hz. Across all nights the fraction is 88%. The strongest five adjacent bins (about 0.52 Hz) supply 20.5% pooled. Excluding the bin at every multiple of 53/32 Hz and the two bins to either side leaves log-power correlations .599, .580 and .396. The 3–8 Hz power centroid correlates −.463, −.525 and −.057 with the cosine, so an annual shift in the center frequency is inconsistent across the intervals.

Run `python spectrum.py --check` beside [midnights.csv](midnights.csv) and its cached recordings, with NumPy and ObsPy. The script verifies every input digest and original block count and RMS before comparing [nightly results](spectral_nights.csv) and [frequency bins](frequencies.csv). Use `--root DIR` to point to a separate input directory.
