# Rebuild the clock challenge from recordings

Run from the directory containing [rebuild.py](rebuild.py) and [candidates.csv](candidates.csv). Use Python 3.12. The script needs no precomputed features, masks or answers.

Put the three public archives in one directory and set `archives` to that directory. Keep them compressed. The two tar files contain the [pinned FLAC conversion](https://huggingface.co/datasets/Emulated-Inc/sci-antarctic-whale-calls-new-mooring/tree/161c87b0f6c2ae0c67efee20b21ff862f67a08a1). The [BioDCASE 2026 development ZIP](https://doi.org/10.5281/zenodo.18832958) supplies the original Balleny WAV files and their annotations. These releases derive from the [IWC-SORP Antarctic blue and fin whale library](https://doi.org/10.26179/5e6056035c01b). Creator credits are in the linked records.

```sh
work=$(mktemp -d)
python3.12 -m venv "$work/venv"
py="$work/venv/bin/python"
"$py" -m pip install numpy==2.2.6 scipy==1.18.1 soundfile==0.14.0
"$py" -I -B rebuild.py "$archives" "$archives/2026_BioDCASE_development_set.zip" candidates.csv "$work/rebuilt"
for file in ranks.bin patterns.txt answers.csv order.csv
do
  cmp "$file" "$work/rebuilt/$file" || exit 1
done
```

The required tar filenames are `train-00.tar` and `train-01.tar`. The output directory must be empty. Use `--workers 1` for a smaller process pool.

The code checks the catalogue and all 1,113 recording digests. It computes ranks from each recording’s first hour with a 101-tap Kaiser resampler and the analytic 15–27 Hz Butterworth response. It parses relative and absolute annotation times separately, clips intervals to the eligible 59 minutes, and assigns their midpoints to five-second bins. The 81 nonempty patterns contain 5,125 marked bins. Seed 20261217 generates one nonzero circular shift per pattern, then a recording permutation. The script checks the SHA-256 digests of all four reconstructed files before writing them. Reproducing those files checks computation on this archive. It supplies no independent field observations.
