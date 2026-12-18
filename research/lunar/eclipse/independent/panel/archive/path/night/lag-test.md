# Does the same short time pattern follow the calendar at other sites?

The Apollo 15 timing analysis uses changes starting 2–15 slots apart in short-period data. The [same UTC comparison](transfer.md) already showed a positive February amplitude contrast at Apollo 15 and a negative one at Apollo 16. Use the existing dates and measurements to ask if these differences are reproduced in changes that share no readings. We have seen the Apollo 15 midnight products.

Use Apollo 15 weights learned through 1974 without refitting. Use regular ten-second blocks at all three sites, largest step 1–8 counts. Require 1,080 such blocks in all nine site and offset combinations for a date. Report the change near February in median lag score, power and lag score divided by power for each site and offset. Check both the full and 1975-onward dates. Expect the score to increase at Apollo 15 and decrease at Apollo 16 at each offset. An effect on a dimensionless ratio would also challenge simple multiplication of the digitized series. The same template need not suit different instruments.

## Mask correction before comparing sites

The first pass returned zero regular blocks at Apollo 14 and 16 and could not fit any three-station results. It required Apollo 15's 28 of 32 short-period positions. [The frame assignments](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html) and the regular missing positions in the records show 30 at Apollo 14 and 29 at Apollo 16. Use each site's own repeating pattern and divide by its own number of valid differences. As a sensitivity check, keep only the positions common to Apollo 15 on every site, allowing for the unknown phase of the first frame in each block. Keep the 1,080-block floor and the original template.
