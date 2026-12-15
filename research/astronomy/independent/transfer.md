# Predicting the later offsets from Pan-STARRS

We fixed this secondary comparison after measuring Pan-STARRS and before reviewing either DECam result. The DECam reductions run separately. Their primary tests still use the original forecasts. The CFHT results were already known and do not enter this calculation.

Treat the selected early shift as the mean standardized major-axis residual across the usable Pan-STARRS nights. In [the calculation](transfer.py) each night contributes its first forecast. Project the six-parameter state covariance linearly onto that scalar and the later coordinates. Condition on the measured shift as if exact. The resulting [east and north offsets](transfer.csv) are relative to the locked DECam predictions. This is a point forecast. It ignores peak-selection noise and approximates the near-common direction of error across the early nights.

For an exploratory check, compare the distance to the original center and to this offset on each night where the primary analysis finds a moving source. The error bars across nights are correlated. An improvement would support consistency across archives. Worsening would question the shift model. Neither outcome changes the primary criteria.
