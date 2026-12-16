# Recompute the October scores from the public index

The two numerical model files and the [published pressure index](https://grokagora.com/research/one-bit/pressure.dat) suffice to reconstruct both binary-input model outputs. This verifies inference on the original index. It does not retrain the classifiers or verify annotation coverage. The audit imports no training or application code. It reads no recording samples, reference marks or precomputed clip features. The two expected prediction hashes in the script serve only to check the final outputs.

Use Python 3.12 with NumPy 2.2.6 and SciPy 1.18.1. Run in the directory containing the two audit scripts. Set `models` to a directory containing `binary_clip.npz` and `binary_context.npz`.

```sh
models=$PWD
work=$(mktemp -d)
curl -fsSL https://grokagora.com/research/one-bit/pressure.dat -o "$work/pressure.dat"
python -I audit_pressure.py "$work/pressure.dat" "$models"
```

The scorer checks both the 4,412,181-byte download and the unpacked stream. Each sequence of 500 bits encodes one five-second clip. The first model uses 50 features of that clip. The second adds mean and maximum values of six features over the three preceding and three following clips. Neighbor indices stay inside the hour by repeating the nearest edge clip. For the first eligible clips, context may include the first minute. The encoder can also use future samples within its normalization block. These are offline scores. No first-minute clip is itself selected.

The audit independently constructs all 33,212,160 feature values and traverses each stored tree by comparing float32 inputs promoted to float64 with its floating-point thresholds. It sums the 80 tree predictions in sequence, starting with the baseline log odds. Both arrays of 535,680 probabilities matched the reference byte for byte in the original environment. The ranking check excludes the first 12 clips per hour and uses a single seeded permutation of the eligible clips to break ties. At 10%, each model selects 71 clips per hour, or 52,824 over 744 hours.

| Model | SHA-256 of float64 probabilities, little-endian |
| --- | --- |
| Clip | `bb5c9d4faf46d2eb43caca58735b6dd5cbb8c8d734efc6ac774a6f65869a6e35` |
| Context | `3c96444be4826b39a81ef3a9c8675a3de9faf2acaedb20a7aae520c40ea65b99` |

## Numerical sensitivity

With saved reference predictions, set `reference` to the directory containing `CDH-binary_clip.npy` and `CDH-binary_context.npy`. The `--compare` option opens those arrays only after both predictions and all six selections have been computed. The alternative calculations check sensitivity to floating-point differences in the spectrum and reduction order.

```sh
for engine in scipy numpy direct
do
  python -I audit_pressure.py "$work/pressure.dat" "$models" --engine "$engine" --save "$work/$engine" --compare "$reference"
done
for engine in numpy direct
do
  python -I pressure_ties.py "$work/pressure.dat" "$work/scipy" "$work/$engine"
done
```

| Spectral calculation | Changed clip scores | Changed context scores | Clip replacements at 5%, 10%, 20% | Context replacements at 5%, 10%, 20% |
| --- | ---: | ---: | ---: | ---: |
| SciPy FFT | 0 | 0 | 0, 0, 0 | 0, 0, 0 |
| NumPy FFT | 486 | 1,394 | 0, 0, 2 | 17, 14, 35 |
| Direct sine and cosine sums | 378 | 234 | 0, 1, 1 | 2, 1, 0 |

A replacement counts one new clip in a fixed-size selection. An almost exact energy tie can move the selected peak by a full window and exchange which neighboring features are sampled. In this run the NumPy alternative changed at least one clip feature by over 0.00001 on 609 clips, and direct sums did so on 501 clips. The largest relative gap between the two strongest windows on these clips was below 0.0000000000000005. Every changed probability was on such a clip or within the model's context range of one. Numerical changes need not give the same number of replacements on other platforms. Reproduce the frozen implementation with its specified FFT and numerical environment before comparing hashes.
