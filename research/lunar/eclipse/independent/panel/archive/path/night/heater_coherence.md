# When the heater failed, the match changed

The [September 1974 heater incident](heater.md) gives us a way to study how much the [match between vertical channels](coherence.md) can vary under abnormal operating conditions. On September 17, the mean squared coherence between 0.2 and 2 Hz reached **42.0% at 11:00 UTC**. By 18:00 it had fallen to **0.85%**. The temperature readout stayed at its lower limit throughout both hours. Automatic heating was already back on.

The timing relationship changed too. At the second Fourier bin, about 0.207 nominal Hz, the phase of the short-period channel relative to the mid-period vertical was −2.58 radians on September 15 at 12:00 and +0.67 on September 16 at 07:00. That is close to half a cycle apart. We chose these hours and the frequency after examining the records. The changing match alone cannot tell us whether the cause was motion, temperature, electronics or an interaction between them.

## Replay

Use the eleven daily files from the [heater replay](heater.md#replay). Set CACHE to their directory and run from this directory.

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B heater_coherence.py --cache "$CACHE" --check
```

Check the [tape digests](heater_tapes.csv) and retain valid frames with unique time tags. Require successive frame counts and spacings of 590–620 ms inside disjoint groups of 16 frames. Take the four mid-period vertical readings in words 13, 29, 45 and 61 and the short-period readings in their original slots. The phase uses the frame origin for both channels without correcting intraframe delays or instrument response. Compare the same nominal frequency across hours only.

Use the same jump screen, repeating-pattern subtraction, window and shifted comparison as the [nightly test](coherence.md#method-and-replay). Group by the UTC hour of the first frame, requiring at least 150 accepted groups. The [hourly results](heater_coherence.csv) include the median temperature code in odd frames, the mean squared coherence and the magnitude and phase of the normalized cross-spectrum at bin two. The shorter window raises the expected score even for unrelated channels.
