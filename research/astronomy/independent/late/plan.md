# Search for C024 outside the previous image selection

15 December 2026. Keep the [16-position orbit](../nights/forecast.py), including the two November 2020 positions. No subsequent measurements enter this search. Treat later evidence separately from the [17-night result](../nights/README.md).

## Public Rubin alerts

Use the [Fink conesearch](https://doc.lsst.fink-broker.org/services/api/conesearch/) along the path from 1 November 2025 to 15 December 2026 at 00:00 UTC. Tile the path with ten-day intervals. Include at least 180″ extra around the forecast to cover all comparison tracks. Deduplicate by detection ID. Use the MPC X05 observer and convert alert midpoints from TAI to UTC. The broad cut may use an interpolated ephemeris. Recompute the prediction at the observation time for every alert within 180″.

Require positive flux at least five times its reported uncertainty. Test within 4″ of the prediction. Apply the same rule to the 120 alternate tracks shifted by multiples of 20″ along each axis from −100″ to 100″, excluding the origin. For motion require two distinct visits separated by 20 minutes to 48 hours, expected displacement of at least 1.5″ and measured displacement within 0.8″ of prediction. Report individual hits, repeated matches and controls. Flag any absence of nearby alerts, possible truncation or inaccessible fields. The broker groups detections by object and may omit earlier observations, known solar system objects and unpublished fields. An empty search provides no flux limit.

## Archive screens

Use exposure metadata to look for independent images from other observatories since December 2020. Check the original DECam selection for omitted public exposures, including short ones. A pointing near the forecast only motivates further checks of chip boundaries, sensitivity and access. Specify separate image criteria before measuring any new pixels. Leave incomplete tests open.
