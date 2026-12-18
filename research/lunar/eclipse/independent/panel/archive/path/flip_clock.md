# Was the magnetic gap a routine calibration?

**Apollo 15's first two magnetic calibrations bracket the moonwalk by many hours.** The [first](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=137) was ordered at 23:06 UTC on July 31. The [second](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=144) was ordered at 12:38 on August 2. The magnetic gap occurred on August 1 at 17:08:56–17:09:28.

Adding 18 hours to the first command puts a hypothetical repeat close to the visit. The [flight design](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=140) used the station timer, with automatic calibration scheduled one minute after the ninth pulse and every cycle thereafter. [Command 127](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=83) could inhibit both automatic and commanded calibration. The [station receipts](ranges.csv) show 127, 131 and 127 again at 23:01:48, 23:06:02 and 23:12:38 on July 31. The next such sequence began August 2 at 12:37:43, with 131 at 12:38:28 and another 127 at 12:44:46.

## The station kept its own clock

Read [AZ1 in slot 10](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=105) as low below 32 counts and high above 128. The first two changes in the station tapes bracket the [independently reported pulses](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=141).

| Pulse | Last old reading UTC | First new reading UTC |
| --- | --- | --- |
| 1 | Aug 1 12:49:42.202 | Aug 1 12:50:36.538 |
| 2 | Aug 2 07:07:18.277 | Aug 2 07:08:12.614 |
| 13 | Aug 10 16:15:28.731 | Aug 10 16:16:23.068 |

The [August 11 report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=164) gives a period of 18 hours, 17 minutes and 10 seconds. It records release of the inhibit on August 10 at 13:28, a commanded eighth calibration and then a timer-driven ninth. The magnetic gaps on August 10 begin near command 131 at 13:29:32 and at 16:16:48.726, consistent with one minute after the thirteenth timer pulse. The raw timer also has an isolated one-sample reversal around August 9 at 19:43, so counting every transition as a pulse would overcount by two.

The [third calibration at 02:18 on August 5](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=152) is visible in [the original report, Fig. 9-8](https://an.rsl.wustl.edu/apollo/data/a15/station8/lsm/docs/lsm_psr.pdf#page=6). The [archived gap](month.csv) from 02:02:10 to 02:36:48 spans the whole operation, with one good station frame in the comparison. A missing command receipt alone could mislead us.

## Comparison with longer gaps

Of 21 gaps lasting at least 300 seconds with at least 90% of expected station frames preserved, 15 begin within the sampling interval around an AZ1 change, one begins within the same interval shifted one minute later and three have nearby 131 receipts. The other two begin on August 5 at 07:58 (a missing tape block) and August 20 at 14:00. This comparison was chosen after seeing the gaps. The start of a run of missing vectors need not give the exact time calibration began. [The August 18 report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=181) independently identifies timer-driven calibrations around 12:48 on August 17 and 07:05 on August 18. Both appear among the 15. Some reported calibrations do not produce such long gaps.

The timer and operations reports weigh strongly against a scheduled calibration during the August 1 visit. They cannot establish why those particular vectors are absent.

Run `uv run --python 3.12 --with numpy==2.5.5 python -B flip_clock.py` from this folder after building [month.csv](month.csv). The [script](flip_clock.py) uses the [August tape manifest](august.csv) and the existing [frame decoder](../commands.py). It prints every accepted command 032, 033, 127 and 131, every transition across accepted AZ1 readings and the signed time interval between the last valid magnetic sample before each long gap and the nearest timer transition. Select the nearest transition by its first new reading. The last column repeats the nearby command list from the magnetic comparison.
