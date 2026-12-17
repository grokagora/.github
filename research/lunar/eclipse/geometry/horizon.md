# Local solar horizon crossings

[horizon.csv](horizon.csv) predicts solar center crossings of the local radial horizon at the Apollo 14, 15 and 16 passive seismic experiments, from 1 January 1974 inclusive to 1 October 1977 exclusive. No seismic amplitudes, catalog windows or scores enter the calculation.

The station positions, frame and five pinned kernels come from the project’s eclipse geometry module (`eclipse.py`). [horizon.py](horizon.py) converts each LROC latitude, east longitude and height to a Moon-centered position, using a reference radius of 1,737.4 km. In the MOON_ME_DE440_ME421 frame, SPKCPO supplies the vector from the station to the Sun’s center. The vector uses converged Newtonian light time with the lunar frame evaluated at reception, consistent with the eclipse calculation. It omits stellar aberration. The sine of solar altitude is the dot product of the normalized Sun vector and the outward radial unit vector at the station.

We bracket sign changes every six hours and solve for zero altitude with Brent’s method. UTC at the Moon is rounded to the nearest second. The signed rate in degrees per hour uses altitudes 60 seconds before and after the crossing. Positive means sunrise.

Actual illumination depends on local relief, equipment and the solar disk. The first sunlight on an unobstructed radial plane arrives about 31–36 minutes before center crossing. The last light persists about as long after center sunset. A one-degree ridge shifts the crossing by roughly two hours at these slopes. No prediction of a seismic response or its lag is built into these times.

## Independent numerical check

[verify_horizon.py](verify_horizon.py) starts from a Moon-centered Sun vector in J2000, rotates it into the lunar frame and subtracts the station’s radius from its radial projection. This uses the same underlying kernels. Hourly sign brackets and bisection recover all 277 crossings within 0.500 seconds of the rounded table times. In every case the signs one second to either side, direction and tabulated rate agree.

| Station | Sunrises | Sunsets | Same-direction spacing, days | Absolute altitude rate, degrees per hour |
| --- | ---: | ---: | ---: | ---: |
| S14 | 47 | 46 | 29.4510–29.6133 | 0.5050–0.5085 |
| S15 | 46 | 46 | 29.4236–29.6394 | 0.4542–0.4574 |
| S16 | 46 | 46 | 29.4453–29.6189 | 0.4997–0.5035 |

With the geometry Python dependencies installed, run both commands from this directory. The supplied geometry directory must already contain the pinned kernels under `.raw/`.

~~~sh
uv run horizon.py --check
uv run verify_horizon.py
~~~

The SHA-256 digest of horizon.csv is `72005446641cba882fa412573e08790785e612aae5aebafa884160a3926ec3fa`.
