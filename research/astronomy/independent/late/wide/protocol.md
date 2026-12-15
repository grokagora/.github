# C024 on two ESA telescope nights

Freeze [eight positions](predictions.csv) and this protocol before retrieving pixels or looking up any stars. Use the same [16 positions and planetary model](../../nights/forecast.py) as the prior screen. No residual from those later tests enters these predictions. Both dates are new to this comparison. We chose the nights after testing the trajectory elsewhere, so this is a targeted follow-up.

## Fields and timing

Use the four available Tenerife OGS images from 22 October 2022 and the four available Tautenburg images from 16 November 2025. We selected them using the CADC image index and ESA NEOCC text headers. A fifth Tautenburg entry at 02:14 UTC has an empty header response and no FITS attachment indicated by HEAD. Exclude it. No access requests or registrations.

Use UTC start plus half the exposure time. The OGS DATE-OBS, TIME-OBS and filename agree with the CADC index within a second. EPOMJD is one day later and is excluded. OGS pointing centers and plate scales are approximate. Tautenburg has a distorted tangent-plane solution, predicted edge margins of 18–49 pixels, and nonsidereal tracking that should streak stars by roughly 5.9″.

## Test

1. Register each detector to Gaia DR3 comparison stars propagated to the exposure epoch using proper motions. Exclude the central 15″ from the calibration stars. Require at least 12 matched stars, median radial residual at most 0.6″ and the projected center inside the detector. Require all four frames per night. Failed registration, missing data or inadequate coverage make the night inconclusive.
2. Smooth with a Gaussian of standard deviation 1.0 pixel at OGS or 1.2 pixels at Tautenburg. At Tautenburg also convolve with a uniform line segment along the header tracking direction and length. Center and scale each smoothed frame by its local median and 1.4826 times its median absolute deviation in a 300″ square clipped at the detector boundary. Require at least 95 percent usable kernel weight, including at the edges.
3. At common offsets relative to the predicted positions, bilinearly sample the four frames and sum the scores divided by two. Use a 0.4″ grid inside a circular radius of 3″ for OGS and 4″ for Tautenburg. Require 90 percent of the grid to have all four images. Select the highest score before applying any veto. Require a joint score at least 6 and at least two individual scores at least 3.
4. Repeat for comparison offsets in east and north from −96″ through +96″ every 12″ except the origin. Use the [prior PS1 reference procedure](../../nights/protocol.md) at the winning sky positions. Reject a persistent peak of at least five within 1″ in any r, i or z reference and require full coverage of that disk in at least two bands at each position. Require at least 60 usable comparison tracks and at most five percent passing at least as strongly as the target. Missing reference coverage cannot turn a failure into support.
5. Report both nights and show the individual scores, calibration quality and comparison counts even if the screen fails. A surviving night supplies only positional support. Shallow exposures, uncertain calibration, chip edges, source confusion and differences in reference depths limit the test. A weak score alone cannot exclude this orbit.
