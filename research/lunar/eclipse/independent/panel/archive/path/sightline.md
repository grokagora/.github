# Later Apollo 15 Central Station check

The [television clip](https://apollojournals.org/alsj/a15/a15v.1475315.mpg) has a resolution of 352 × 240 pixels. The white suit, backpack, station roof and antenna are visible. The cells cannot be resolved. This is a geometric consistency check of the later visit.

## Time

Match the [three consecutive speech turns](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1475424) at GET 147:54:24, 147:54:30 and 147:54:36 to approximately 70.5, 76.8 and 82.2 seconds into the clip. Use the first words after the ground radio tone. The three offsets put the beginning at 17:27:13.5, 17:27:13.20 and 17:27:13.80 UTC. Rounding the median to half a second gives 17:27:13.5 UTC. A ±2 s inspection window checks sensitivity to approximate alignment. The actual synchronization uncertainty is unknown.

## Map

In [NASA SP-289, fig. 5-52](https://apollojournals.org/alsj/a15/as15psr.pdf#page=119), the legend identifies the dot inside the rover symbol as the television camera. To reproduce the crop with the page upright, run

```sh
pdftoppm -f 119 -l 119 -scale-to 9120 -x 1930 -y 1410 -W 1420 -H 804 -png -singlefile as15psr.pdf rover_zoom
```

With the top-left pixel as origin, the Central Station dot is near (287, 115) and the TV camera dot near (1010, 491). This puts the camera 723 image pixels east and 376 south. Its bearing from the station is approximately 117.5° clockwise from north. The bearing is read from a printed map and has no survey-grade precision.

## Projection

The [solar azimuth](sun.csv) was approximately 107.1° and elevation 31.3° for the site at 17:28–17:29 UTC on 1 August 1971. The [photograph from the north](https://apollojournals.org/alsj/a15/AS15-86-11592HR.jpg) and [instrument description](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=130) place the cells at the northwest corner. An observer southeast of the station looking back toward it sees north-northeast to the right. With camera bearing B and solar azimuth A, a ray toward the Sun rises by tan(elevation) and moves right by sin(B − A) per horizontal metre. At the mapped bearing the ray rises about 0.61 m and shifts about 0.18 m right. The ray from the detector therefore projects above and to the right of that corner.

## Image check

The zoomed roof spans roughly columns 193–253. A level square aligned to the cardinal directions puts its northwest corner near column 232. The antenna mast crosses the roof around column 217. These are estimates, with uncertainty from camera roll, equipment alignment, image blur and the shape of the sunshield. At 17:28:47.582 and 17:28:56.638 UTC the astronaut's torso and pack remain to the left of the mast. The [script](television.py) compares a rectangular patch on the suit side (x = 130–160) to a patch above the inferred detector side (x = 229–259), both at y = 10–89. Every frame in each ±2 s window has hundreds of bright pixels on the suit side and at most eight on the detector side. The patches were selected by inspection to illustrate the visible separation.

The two later solar readings are consistent with an unobstructed view of the Sun. At 17:28:28.262 UTC the pilot overlaps the station in the camera view, so that sample remains ambiguous. The sequence cannot recover the astronaut's position at the earlier bubble check.

Run `python3.12 -IBS television.py` with curl and ffmpeg. In the native file the four relevant frames are approximately 48.80, 74.76, 94.08 and 103.14 seconds from the start. The last two measurements are AX5 = 33 and AX6 = 44. A rejected frame 0.605 seconds before AX5 did not contain a solar measurement. The script checks the file hash. To see the frames, run the following in this directory.

```sh
for offset in 48.80 74.76 94.08 103.14
do
  ffmpeg -v error -i .raw/a15v.1475315.mpg -ss "$offset" -frames:v 1 ".raw/view-$offset.png"
done
```
