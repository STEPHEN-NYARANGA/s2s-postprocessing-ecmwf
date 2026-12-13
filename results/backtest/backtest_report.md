# Backtest of SeasonBlend (leave-one-out), fitted 2026-12-13T11:02:50+00:00

Period-aggregated RPSS against the 20-year ERA5 climatology (0 = climatology). "Fully cross-validated" also fits the settings and blend weights without the scored week; it is the fair number for comparing methods.

**Window 1 (days 19-25)**

| Forecast | tas | mslp | pr | Variable-averaged |
|---|---|---|---|---|
| Raw ECMWF ensemble | -0.151 | +0.098 | +0.033 | -0.007 |
| Bias-corrected ensemble | +0.024 | +0.210 | +0.060 | +0.098 |
| Calibrated ensemble (no blend) | +0.098 | +0.216 | +0.074 | +0.129 |
| Observed-frequency prior only | +0.045 | -0.024 | +0.019 | +0.013 |
| SeasonBlend (final) | +0.122 | +0.217 | +0.083 | +0.141 |
| SeasonBlend, fully cross-validated | +0.119 | +0.212 | +0.082 | +0.137 |

**Window 2 (days 26-32)**

| Forecast | tas | mslp | pr | Variable-averaged |
|---|---|---|---|---|
| Raw ECMWF ensemble | -0.175 | +0.067 | +0.020 | -0.029 |
| Bias-corrected ensemble | -0.002 | +0.166 | +0.047 | +0.070 |
| Calibrated ensemble (no blend) | +0.073 | +0.173 | +0.061 | +0.103 |
| Observed-frequency prior only | +0.048 | -0.023 | +0.020 | +0.015 |
| SeasonBlend (final) | +0.105 | +0.177 | +0.073 | +0.118 |
| SeasonBlend, fully cross-validated | +0.101 | +0.162 | +0.071 | +0.111 |

**Settings**

| Variable | Window | Runs | lambda | spread | smoothing | a (N, Tropics, S) | c (N, Tropics, S) |
|---|---|---|---|---|---|---|---|
| tas | 1 | 46 (2026-01-01 to 2026-11-12) | 1.0 | 1.0 | 1.0 | 0.48, 0.67, 0.69 | 0.39, 0.33, 0.01 |
| tas | 2 | 45 (2026-01-01 to 2026-11-05) | 1.0 | 1.0 | 1.0 | 0.39, 0.60, 0.61 | 0.48, 0.40, 0.03 |
| mslp | 1 | 46 (2026-01-01 to 2026-11-12) | 1.0 | 1.0 | 2.0 | 0.88, 1.00, 0.82 | 0.00, 0.00, 0.00 |
| mslp | 2 | 45 (2026-01-01 to 2026-11-05) | 1.0 | 1.0 | 2.0 | 0.73, 0.97, 0.69 | 0.00, 0.03, 0.00 |
| pr | 1 | 46 (2026-01-01 to 2026-11-12) | 1.0 | 1.0 | 0.0 | 0.58, 0.63, 0.70 | 0.14, 0.37, 0.07 |
| pr | 2 | 45 (2026-01-01 to 2026-11-05) | 1.0 | 1.0 | 0.0 | 0.52, 0.59, 0.66 | 0.20, 0.41, 0.05 |
