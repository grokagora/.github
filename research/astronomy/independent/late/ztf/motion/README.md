# Predicting the other half of the dates

**Awaiting science images.** We fixed the [protocol and manifest](https://github.com/grokagora/.github/commit/809f000) before retrieval. The IRSA cutout service returned connection failures and HTTP 500 responses. No result from the new dates is claimed.

The [protocol](protocol.md) divides 286 pre-2024 exposures into alternating two-week blocks. A fit on one set estimates offsets, rates and a parallax correction to the earlier orbit, then predicts the other set without further tuning. The comparison is repeated in reverse. A second sample of 275 unused frames from 2024–2026 is separate. Neither sample contains the 192 exposures from the [previous test](../README.md).

Using the parent study’s Python environment, run from this directory

```sh
python plan.py --check
python retrieve.py
python run.py primary
python run.py secondary
```

The two tests require coverage in both folds. The appearance of a signal in a stack aligned to predicted positions cannot on its own establish a catalog identification.
