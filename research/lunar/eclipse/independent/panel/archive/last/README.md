# Apollo’s last instrument commands on tape 8107

On 30 September 1977, four passive seismometers and the seismic channel of a lunar gravimeter stopped returning waveforms, one station at a time. All five stations kept transmitting housekeeping data to the end of this recording. The last accepted command visible here removed power from the Apollo 15 seismometer heaters. [NASA’s termination report, pp. 5-2 and 4-41](https://www.lpi.usra.edu/lunar/ALSEP/pdf/NASA%20RP-1036.pdf#page=109) documents a request to keep the radios on for interferometry and [intermittent monitoring into 1978](https://www.lpi.usra.edu/lunar/ALSEP/pdf/NASA%20RP-1036.pdf#page=101).

## Replay

Run from this directory with Python 3.9 or newer. The first command downloads one public file into memory. The second uses a local copy. Either verifies the tape hash, frame integrity and [last.csv](last.csv). Omit `--check` to print the CSV.

```sh
python3 last.py --check
python3 last.py --check --tape /path/to/wtn.21.4
```

Source [JAXA DARTS normal work tape wtn.21.4](https://data.darts.isas.jaxa.jp/pub/apollo/pse/wtns/wtn.21.4), original tape 8107, 13,749,152 bytes. SHA-256 `e5b8f3a56d1ed2dcc468c4eba52c481825556d0d79bf3f4ade5d216d44bf056b`.

## What the station links returned

All times are UTC frame tags on 30 September. The command verification word reports acceptance on the downlink. The millisecond digits identify the frame on the tape. A frame spans about 0.604 s, and radio travel time is uncorrected. The physical switching instant on the Moon is less certain.

| Apollo | Instrument to standby | Verification | First frame entirely 1023 | Last accepted code and time | Last frame on tape | [Final report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=195) PDF pages |
|---|---|---|---|---|---|---|
| 14 | PSE 037 | 17:16:03.971 | 17:16:04.575 | 037 at 17:16:03.971 | 18:50:57.779 | 196–197 |
| 12 | PSE 037 | 17:19:04.282 | 17:19:04.282 | 031 at 17:21:03.826 | 18:50:57.784 | 197 |
| 16 | PSE 037 | 17:46:03.993 | 17:46:03.993 | 037 at 17:46:03.993 | 18:50:57.421 | 195–196 |
| 17 | LSG 053 | 18:13:04.186 | 18:13:04.186 | 057 at 18:15:03.733 | 18:50:57.986 | 195 |
| 15 | PSE 037 | 18:22:03.605 | 18:22:03.605 | 041 at 18:23:43.223 | 18:50:57.573 | 196 |

The reader walks backward from the last frame to find the continuous run of all-ones waveforms at each site. Together these runs contain 1,266,702 ten-bit words equal to 1023. This is a fixed digital pattern. The data cannot establish that the ground stopped moving. Other electronics continued to report. Apollo 16’s magnetometer word 17 returned 99 distinct values in 6,450 frames from the standby verification onward.

The [Apollo 15 handbook, pp. 5-14 to 5-16](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=65) distinguishes standby, 037, from removing heater power, 041. Apollo 15’s power status AB4 moved from 1 to 72 after standby and back to 1 after 041. Apollo 12, 14 and 16 remained in standby according to [NASA RP-1036, p. 4-6](https://www.lpi.usra.edu/lunar/ALSEP/pdf/NASA%20RP-1036.pdf#page=66).

## Two apparent discrepancies

**Dust detectors.** The [Apollo 12 handbook, p. 5-6](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000672954.pdf#page=68) and [Apollo 15 handbook, pp. 7-1 to 7-2](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=128) describe how command 031 switches off the solar-cell outputs. The temperature channel can still report. After 031 every subsequent cell reading was zero on Apollo 12 (298 of 298) and 15 (226 of 226). On Apollo 14 there was no accepted 031 in this interval. All 467 readings remained positive and the final AX4, AX5 and AX6 readings were 62, 73 and 82. The [19:00 GMT report, PDF pp. 196–197](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=196) lists all three detectors as on. [RP-1036, p. 4-31](https://www.lpi.usra.edu/lunar/ALSEP/pdf/NASA%20RP-1036.pdf#page=91) lists all three as off. Neither description matches all three sets of cell outputs at the end of this tape. The recording ends roughly nine minutes before the report time. A later change or a difference in the definition of detector status remains possible.

**Apollo 17.** Command 053 put the lunar surface gravimeter (LSG) in standby. Its AG10 converter channel fell from 133 to 0. Command 057 addressed a separate instrument, the lunar seismic profiling experiment (LSPE). Its AB11 status read zero in all 156 observations, including the samples bracketing 057. The [Array E handbook, pp. 5-24 to 5-26](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEPSysHandbook_A5_ArrayE.pdf#page=82) explains that LSPE has no physical standby mode, though its power distribution telemetry can indicate standby. [Table 6-VIII, pp. 6-16 to 6-17](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEPSysHandbook_A5_ArrayE.pdf#page=132) puts zero in the OFF band. The [19:00 report, PDF p. 195](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=195) calls LSPE standby. The tape shows an accepted OFF command with no observed state change, consistent with [RP-1036, p. 4-26](https://www.lpi.usra.edu/lunar/ALSEP/pdf/NASA%20RP-1036.pdf#page=86).

## Reading the evidence

- The replay starts at 16:30 UTC, after earlier tracking interruptions and before the shutdown sequence. It checks all 70,046 frames through the last five records, followed by 60 records of 0x11 padding. Each station passes time flag, bit lock, sync, 90-frame progression, 600–608 ms cadence, mode and embedded station ID checks. The [work tape layout](https://darts.isas.jaxa.jp/missions/apollo/format/Work_N_Format.html) and [word allocations](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html) specify the field positions.
- CSV `record` counts from zero after the two 16-byte headers. A frame begins at byte `32 + 96 * record`. Word numbers start at one. Housekeeping word 33 rotates with the frame count, giving each channel one observation every 54.34 seconds. Counts are decimal except for the three-digit octal command codes. See the [Apollo 12 channel map](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000672954.pdf#page=89) and [Apollo 14 channel map](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEPTapeDescription.pdf#page=117).
- Accepted command words have two leading zeros and a final one. The seven intervening bits hold the code. Command 177 is unassignable. See the [1976 command book, table 5.1-3](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%23187%20-%20ALSEP%20Command%20Data%20Format%20Control%20Book_061976.pdf#page=79) and [verification format, p. 6.2-1](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%23187%20-%20ALSEP%20Command%20Data%20Format%20Control%20Book_061976.pdf#page=86). `last_verification` can repeat an event already listed.
- `last_non_1023` identifies the final differing waveform slot, which may contain a switching transient. `first_all_1023` counts every subsequent waveform word including that entire frame. The PSE check covers long- and short-period waveforms, excluding tidal and temperature channels. The LSG check covers its 31 seismic slots.
- For `last_cell`, `samples` and `distinct` cover readings from 031 onward, or the full interval when 031 is absent. For `last_status` they cover the full interval. For `last_magnetometer` they begin at PSE standby. For `last_frame`, `samples` counts all checked frames at that site.
