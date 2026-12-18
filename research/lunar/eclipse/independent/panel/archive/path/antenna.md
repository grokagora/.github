# Could pointing the antenna darken the cells?

**At Apollo 15 the antenna pointed farther away from the sunlight line as it rose.** Its 23-inch helix adds about 26 cm to the sideways separation from the line joining the detector to the Sun. At Apollo 14 the same length brings the tip only about 3 cm closer. Ordinary pointing adjustments look unlikely to explain the light loss. A displaced mount, cable, gloved hand or other object is a different question.

## Two levels

[The mission plan, figure 2-13](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%23204%20-%20Apollo%20Mission%20J-1_Mission%20Sci%20Doc%20Plan_Rev_051571.pdf#page=91) shows two distinct levels. The station roof has a level with two marked rings. The aiming assembly higher on the mast has a separate level with a half-degree tolerance. The [pilot's checklist](https://apollojournals.org/alsj/a15/a15ev1lmp23.jpg) separates checking the station alignment from leveling and aligning the antenna. The [earlier exchange](https://apollojournals.org/alsj/a15/a15.eva1post.html#1285718) mentions a Sun compass. Both assemblies have shadow references. The [description of the edge of a black mark](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473654) could fit a ring on the roof, but the transcript does not uniquely identify the level.

[Drawing 3.1](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=25) places AT1 near the roof level. [AS15-86-11592](https://apollojournals.org/alsj/a15/AS15-86-11592HR.jpg) shows the mast and solar cells on opposite sides. [AS15-87-11845](https://apollojournals.org/alsj/a15/AS15-87-11845HR.jpg) shows the tilted antenna and aiming assembly in the later panorama. Neither picture captures the first dip. [Two overlapping frames](panorama.md) from that later panorama also show the direction of the antenna shadow.

## A test independent of height

Use east, north and up coordinates. For solar azimuth A, a unit vector across the projected sunlight line is n = (cos A, −sin A, 0). Positive distance is on the mast side. At latitude φ and east longitude λ, approximate the direction toward mean Earth by v = (−sin λ, −sin φ cos λ, cos φ cos λ) in a spherical Moon model. This aims toward the point above lunar latitude and longitude zero in the far field. Projection onto n ignores height. An object needs to reach this line laterally before its height can matter.

The [aiming procedure](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB_Chg1-red.pdf#page=137) targets mean Earth within 0.7° after proper alignment. Actual angles during handling are unknown. Use the existing [solar azimuths](sun.csv) and [station coordinates](geometry.py). The signed component n·v is +0.4389 at Apollo 15 and −0.0532 at Apollo 14. Even a 15° pointing error at Apollo 15 leaves the upper end farther away. The axis would have to depart from the nominal direction by at least 26° for the projection even to begin closing.

To allow for a pointing error of θ in any direction, the minimum transverse component is sin(arcsin(n·v) − θ) for these angles. Use the [23 × 1½ inch helix and five-inch launcher with a two-inch skirt](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=57). Enclose the launcher in a sphere of radius √(2.5² + 2²) inches about the center of the ground plane. For the tube take its radius plus any movement toward the line over its length. Subtract the larger of those two reaches from the modeled mast separation. The result is a **minimum lateral offset of the launcher center from the mast** needed to intercept the central ray. It includes any built-in offset, tilting or movement of the mount.

| Site | Nominal square model, 0.7° pointing error | Reduced separation, 5° adverse yaw and 15° pointing error |
| --- | ---: | ---: |
| Apollo 14 | 61.5 cm | 25.6 cm |
| Apollo 15 | 37.0 cm | 12.7 cm |

The [results](antenna.csv) use the same illustrative mast positions as the [earlier check](README.md), 0.68 m east and either 0.68 or 0.50 m south of the detector. The 5° yaw changes the modeled station layout relative to the Sun. The 15° cone independently tests a large error in aiming at Earth. Neither is a measured error. This calculation omits the finite solar disk, the width of the cells and the shape of the gimbal. It does not bound everything attached to the station. The 3½-inch offset quoted in the aiming procedure is for the antenna level alone. Its projected center would still miss the line by about 12 cm at Apollo 15 in the adverse layout if the mechanism were centered on the mast.

Run `python3.12 -IBS antenna.py` from this folder to rebuild the table.
