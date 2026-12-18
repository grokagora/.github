# Did another seismometer at Hadley hear the same year?

**The second vertical sensor failed the test we set in advance.** The short-period record rises toward February in both groups of nights. The other vertical channel has a small positive association in one group and a negative one in the other. The evidence supports a seasonal pattern in one instrument. A change in the motion of the Moon remains unconfirmed.

[Plan before retrieving the three components](axes-test.md) · [Paired records](components.csv) · [Scores](axes.csv) · [Tracking stations](receivers.md) · [All 76 midnights](README.md)

## Two vertical sensors, same six hours

The [XA archive](https://iopscience.iop.org/article/10.3847/PSJ/ac87af) distinguishes a short-period sensor (SHZ) from three mid-period components. We compared the two vertical channels on exactly the same dates. The [mode codes](https://pds.nasa.gov/datastandards/documents/dd/v1/PDS4_PDS_DD_1O00/webhelp/all/ch09s03.html) refer to the mid-period instruments. All flat-mode nights were in the later years, so time and mode are confounded.

| Mid-period response | Nights | February vs SHZ | February vs MHZ | SHZ vs MHZ | Residual correlation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Peaked (00) | 54 | +.615 | +.207 | +.224 | +.061 |
| Flat (01) | 22 | +.616 | −.212 | −.067 | +.141 |

Each entry is a correlation. February denotes a fixed annual cosine peaking on February 1. We took logs of nightly fluctuations and removed a linear trend plus an annual sine and cosine from each series for the last column. Excluding blocks with jumps over eight counts on the mid-period instrument gives the same rounded vertical results. In the 12 later peaked-mode nights the two vertical sensors correlate at +.534, falling to +.041 after removing those terms. These subsets have few independent seasons.

The horizontal components give little support either. For MH1 the February correlations were −.141 on 50 nights and +.012 on 22. For MH2 they were −.021 on 54 nights and −.114 on 22. Four peaked-mode MH1 nights failed the threshold for varying blocks. If constant blocks count toward coverage some nightly medians are zero and the log correlation is undefined. The scores leave those entries blank.

**[One night had a known fault.](heater.md)** The [weekly operations report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1974.pdf#page=264) records an unintended command that disabled automatic thermal control from September 13 to 16, 1974. Mission control reported all three long-period axes off scale at the start of support on the 16th. Omitting that midnight as an additional check gives +.608 for SHZ and +.235 for MHZ in peaked mode. The flat-mode result is unchanged.

## What this test can exclude

A broad change affecting both vertical records in the same way would have been easier to explain as a common source. This test misses much of the [frequency range](spectrum.md) where SHZ varies. At 6.625 nominal samples per second, the mid-period data can only resolve frequencies up to 3.3125 Hz. The sensor responses differ and many changes are a single digital step. A real higher-frequency ground signal and a seasonal electronic effect remain plausible.

## Replay

Run from this directory. The [script](axes.py) retrieves separate three-component [EarthScope records](https://ngf.earthscope.org/mda/XA/S15/) for the 76 original six-hour windows. It writes one SHA-256 per file alongside the results. Split each trace into disjoint 66-sample blocks and require at least 60 adjacent valid differences, ignoring the archive's missing code of −1. Take the median root mean square change over at least 1,080 varying blocks. The SHZ comparison uses the [original scores](midnights.csv). The jump screen in this table applies only to the added channels.

```sh
uv run --python 3.12 --with numpy==2.5.5 --with obspy==1.5.2 python -B axes.py
git diff --exit-code -- components.csv axes.csv
```
