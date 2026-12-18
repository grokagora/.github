# Did recorded motor and heater commands explain the forecast?

**The yearly curve still beat the average when we excluded hours within 12 hours of a recorded motor or thermal command. At 24 hours it lost.** The wider exclusion left only 10 later nights. Their midnights covered just six calendar months of the year, with none in August. Restoring those excluded hours while keeping the same nights also left the yearly curve behind the average.

We repeated the [cross-midnight forecasts](crossover.md) with the same four-hour minimum on each side per night. Each row uses separate fits. Lower pooled log error is better.

| Hours excluded | Earlier nights | Later nights | Later hours | Offset means | Year | 354 days | 27.32 days | 32.13 days |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| None beyond the original screen | 42 | 34 | 447 | .08371 | .07989 | .08087 | .09062 | .08365 |
| Motor or thermal command within 12 h | 38 | 28 | 310 | .08704 | .08013 | .08314 | .09297 | .08776 |
| Motor or thermal command within 24 h | 16 | 10 | 107 | .08392 | .08763 | .09190 | .09061 | .08803 |
| Same nights as the 24 h test, hours restored | 16 | 10 | 133 | .08396 | .08590 | .08905 | .08804 | .08541 |
| Motor within 24 h | 16 | 12 | 130 | .07952 | .08223 | .08661 | .08566 | .08368 |
| Thermal within 24 h | 40 | 32 | 415 | .08520 | .08130 | .08225 | .09167 | .08471 |
| More than 10% of blocks failed jump screen | 42 | 33 | 413 | .08325 | .07822 | .07929 | .08961 | .08316 |
| Either the 24 h or jump exclusion | 15 | 7 | 77 | .08225 | .08363 | .08797 | .08856 | .08873 |

The yearly curve had lower pooled error than the sidereal model on every row. At 24 hours the sidereal model predicted early hours more accurately (.07794 vs .08273), and the yearly model predicted late hours more accurately (.09227 vs .10171). The strong exclusions change both the hours and the seasonal coverage. These comparisons cannot rule out effects from the equipment.

The [supplementary command lists](calibration.md#replay) contain 5,316 distinct accepted motor and thermal receipts with neither flag set. All 19 distinct receipts in the [September 1971 tape check](leveling.csv) and eight in the [September 1977 heater check](heater15_commands.csv) matched exactly. At least one receipt appears in every month from July 1971 through September 1977, but the longest gap is over 14 days. The lists cannot establish continuous coverage, the duration of a setting or the absence of equipment faults.

[Follow-up plan](crossover-control.md) · [Every model and matching sample](crossover_control.csv) · [Distances to commands in 1,020 qualifying hours](crossover_control_hours.csv)

To replay, place the two [command files](calibration.md) in .raw and run `python -B crossover_control.py --check` from this directory.
