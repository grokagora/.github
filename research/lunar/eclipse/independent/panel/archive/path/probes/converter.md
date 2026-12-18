# Could a single readout change imitate both thermometers?

**A shift in the gain and offset shared by four consecutive channels cannot reproduce the readings at either visit.** This test allows the converter to change both at once, providing it then stays steady for 1.812 seconds and the four underlying sensor voltages have stayed fixed since the preceding scan.

The [A2 handbook](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=97) describes the analog multiplexer and eight-bit converter. [Slots 27–30](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=102) cover the roof thermometer AT1, a separate thermal plate AT4, a heat flow supply AH1 and the solar cell plate AX2. These are [raw counts](readings.csv) on August 1, 1971. The times refer to AT1 in UTC.

| Scan | AT1 | AT4 | AH1 | AX2 |
| --- | ---: | ---: | ---: | ---: |
| 17:09:47.113 | 172 | 100 | 115 | 244 |
| 17:10:41.450 | 169 | 100 | 115 | 247 |
| 17:11:35.787 | 169 | 100 | 115 | 254 |
| 17:27:53.849 | 172 | 100 | 115 | 244 |
| 17:28:48.185 | 169 | 100 | 115 | 248 |

Before each visit the roof reading is exactly halfway between 100 and 244. A common linear conversion with an offset preserves that relationship before rounding. During each visit the roof reading fell three counts, while the midpoint rose.

To allow for rounding, let each reading vary by half a count. Each difference then has an uncertainty of one count. At the first check the gap from AT4 to AT1 shrank from 72 to 69. The largest possible gain is 70/71, or 0.986. The gap from AT1 to AX2 grew from 72 to 78, requiring a gain of at least 77/73, or 1.055. No gain satisfies both. At the second check the lower bound rises to 78/73. Even allowing **one full count per reading**, the first bound is at most 71/70 and the second at least 76/74. AH1 serves as an extra stable reading outside the calculation.

The [12 V roof sensor circuit](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=33) uses a nickel wire in a voltage divider. The [dust detector schematic](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=131) shows the plate sensor on unswitched power, while commands 027 and 031 control the solar amplifiers. In [both two-minute checks](scans.csv), the 0.25 V and 4.75 V calibration readings in slots 2 and 3 stayed at 13 and 242. The +12 V monitor in slot 50 read 203 and 203 during the first check, 203 and 204 during the second. These are sampled at other times and could miss short transients.

The result excludes only a shared conversion change of this simple kind. It leaves local electrical interference, faster changes, a nonlinear response, corrupted words and actual changes in the sensor voltages open. The second visit still has an invalid value and a bit-error flag immediately before the sequence. This test cannot determine the thermal cause or identify the object in the sunlight.

Run `python3 -IBS converter.py` here to check the four slots and the bounds against [readings.csv](readings.csv).
