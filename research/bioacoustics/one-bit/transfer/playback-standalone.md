# Reproduce the playback test from source recordings

[playback.py](playback.py) takes one archive group at a time. It reads original recordings and annotations, checks the inputs against the study's SHA-256 digests and prints counts as CSV. There are no model files, saved predictions or intermediate arrays to obtain. The smallest run uses about 186 MB of downloads.

| Input | Marked clips | Correct | Incorrect | Tied | Accuracy |
| --- | ---: | ---: | ---: | ---: | ---: |
| Antarctic FLAC, eight deployments | 4,672 | 3,876 | 649 | 147 | 84.54% |
| Antarctic WAV, three additional deployments | 11,367 | 8,477 | 2,712 | 178 | 75.36% |
| Antarctica combined | 16,039 | 12,353 | 3,361 | 325 | 78.03% |
| Azores, October 2022 | 9,510 | 7,534 | 1,899 | 77 | 79.63% |

Accuracy is (correct + 0.5 × tied) / marked clips. Sum the first two rows' counts before dividing to reproduce the Antarctic result. Ross Sea had no eligible marked clips and contributes zero votes.

## Setup

Start in a clean directory containing the script. The following commands use Python 3.12 and curl. Each section runs independently after setup. Skip the download commands if you already have the inputs.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.2.6 scipy==1.18.1 soundfile==0.14.0
```

## Azores pressure recordings

The [WhaleSeg](https://arxiv.org/abs/2609.13281) all-SNR table has October marks in 80 UTC hours across five days. The following 15 six-hour [EarthScope](https://service.earthscope.org/fdsnws/dataselect/1/) requests cover those hours at [São Jorge](https://doi.org/10.7914/d5w4-v395), channel `4U.SJO03..CDH`. A directory containing the full month works too. The pinned miniSEED reader emits a deprecation warning.

```sh
python -m pip install mseedlib==0.0.10
curl -fsSL 'https://anonymous.4open.science/api/repo/WhaleSeg-2B13/file/data/processed_annotations/all_annotations_all_SNR.csv' -o all.csv
mkdir -p CDH
python - <<'PY'
from datetime import datetime, timedelta
from subprocess import run

url = "https://service.earthscope.org/fdsnws/dataselect/1/query?network=4U&station=SJO03&channel=CDH&location=--"
for stamp in "17T18 18T00 18T06 19T00 19T06 19T12 19T18 20T00 20T06 20T12 20T18 21T00 21T06 21T12 21T18".split():
    start = datetime.strptime("202210" + stamp, "%Y%m%dT%H")
    end = start + timedelta(hours=6)
    query = f"{url}&starttime={start.isoformat()}&endtime={end.isoformat()}"
    run(["curl", "-fsSL", "--retry", "3", query, "-o", f"CDH/202210{stamp}.mseed"], check=True)
PY
python playback.py october CDH all.csv
```

## Antarctic FLAC recordings

The [pinned training archives](https://huggingface.co/datasets/Emulated-Inc/sci-antarctic-whale-calls-new-mooring/tree/161c87b0f6c2ae0c67efee20b21ff862f67a08a1) total 2.37 GB. Keep both tar files together. The first contains annotations for both.

```sh
base=https://huggingface.co/datasets/Emulated-Inc/sci-antarctic-whale-calls-new-mooring/resolve/161c87b0f6c2ae0c67efee20b21ff862f67a08a1
mkdir -p primary
curl -fsSL --retry 3 "$base/train-00.tar" -o primary/train-00.tar
curl -fsSL --retry 3 "$base/train-01.tar" -o primary/train-01.tar
python playback.py primary primary
```

## Additional Antarctic WAV recordings

The [BioDCASE development ZIP](https://zenodo.org/records/18832958) is 5.59 GB. The script reads only Balleny Islands 2015 and Elephant Island 2013 and 2014. These have no recording keys in common with the FLAC group. An existing `sparse.zip` containing these members and their annotation tables works unchanged.

```sh
curl -fsSL --retry 3 'https://zenodo.org/records/18832958/files/2026_BioDCASE_development_set.zip' -o development.zip
python playback.py extra development.zip
```

## What this checks

The replay counts each complete five-second clip containing a marked interval midpoint once. It clips each interval to eligible time first, excluding the first minute of each recording or UTC hour and any incomplete final clip. The Antarctic labels are `bp20` and `bp20plus`. October uses the explicit UTC columns.

Within each recording or hour, the script resamples independent 250 Hz clips to 100 Hz and applies a symmetric 15–27 Hz filter. Each bit indicates whether the sample exceeds 2.5 times the block mean absolute filtered amplitude. The mean includes up to 60 consecutive clips, omitting the first and last 10 samples per clip. The first minute contributes to this scale. Only blocks needed for scoring are filtered.

The scorer compares the strongest match to three descending sweeps in a 500-bit vector with the strongest match in its exact reflection. Higher chronological score wins. Peaks are rounded to 11 decimal places before comparing. The reversal occurs **after resampling**. Reversing the original 250 Hz clip first would shift the sampling grid by six milliseconds.

The test measures playback direction in clips selected using existing annotations. It gives no estimate of detection accuracy in continuous recordings. This short replay covers the two regional marked-clip results. Other archives, phase controls, same-file comparisons and uncertainty estimates require the full study.
