# Which way did the antenna lean?

Two [overlapping views](https://apollojournals.org/alsj/a15/images15.html#11843) from the later panorama show the antenna casting a long thin shadow across the soil. The photographer's helmet shadow provides an approximate bearing away from the Sun. On horizontal ground, a vertical rod would cast a parallel shadow. In both frames the antenna shadow veers to the south, consistent with the direction [predicted from mean Earth pointing](antenna.md).

| Frame | Tip | Base by gimbal | Helmet crown | Estimated turn south | Grid range |
| --- | --- | --- | --- | ---: | ---: |
| [AS15-87-11843](https://apollojournals.org/alsj/a15/AS15-87-11843HR.jpg) | 1637,1463 | 1926,1663 | 1130,1968 | 14.8° | 6.8° to 25.9° |
| [AS15-87-11844](https://apollojournals.org/alsj/a15/AS15-87-11844HR.jpg) | 978,1438 | 1248,1614 | 513,1988 | 13.4° | 5.9° to 22.9° |

Coordinates are manual picks in pixels from the top left of each 2340 × 2364 scan. In a pinhole model, intersect the rays through these pixels with a horizontal plane one camera height below the camera. Subtract the bearing from base to tip from the bearing toward the helmet crown. The unknown camera height cancels. For an antenna pointing toward mean Earth, subtract its vertical component times cotangent of the solar elevation along the Sun's projected bearing from its horizontal vector. At [107° azimuth and 31.2° elevation](sun.csv) the expected turn is **17.3°**.

The [script](panorama.py) uses a common approximate image center (1130,1190), horizon row 600 near the distant plain, zero roll and a 2730 px focal length from about 455 px per [10 mm grid interval](https://apollojournals.org/alsj/alsj-reseau.html) assuming a 60 mm lens. The grid varies the horizon among rows 500, 600 and 700, roll by ±2°, focal length to 2500 and 3000 px and each coordinate independently by ±5 px for the tip, ±10 px for the base and ±25 px for the helmet.

These ranges test assumptions. They are not confidence intervals. The true ground slope and the separation between the camera and helmet are unknown. At a virtual horizon of row 960, the minimum turn falls below 1.2° in both views. A lateral helmet displacement of 25 cm at a ground range of 3 m could change the inferred angle by nearly 5°. Both photographs show one later scene. They check the direction of the antenna after the dip and cannot tell us what blocked the cells during the dip.

Run `python3 -IBS panorama.py` to print the estimates.
