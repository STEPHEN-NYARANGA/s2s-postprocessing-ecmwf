# Backtest of SeasonBlend (leave-one-out), fitted 2026-12-06T09:37:23+00:00

Period-aggregated RPSS against the 20-year ERA5 climatology (0 = climatology). "Fully cross-validated" also fits the settings and blend weights without the scored week; it is the fair number for comparing methods.

**Window 1 (days 19-25)**

| Forecast | tas | mslp | pr | Variable-averaged |
|---|---|---|---|---|
| Raw ECMWF ensemble | -0.153 | +0.096 | +0.032 | -0.009 |
| Bias-corrected ensemble | +0.023 | +0.208 | +0.060 | +0.097 |
| Calibrated ensemble (no blend) | +0.097 | +0.214 | +0.074 | +0.128 |
| Observed-frequency prior only | +0.043 | -0.027 | +0.020 | +0.012 |
| SeasonBlend (final) | +0.121 | +0.215 | +0.083 | +0.140 |
| SeasonBlend, fully cross-validated | +0.118 | +0.210 | +0.081 | +0.136 |

**Window 2 (days 26-32)**

| Forecast | tas | mslp | pr | Variable-averaged |
|---|---|---|---|---|
| Raw ECMWF ensemble | -0.179 | +0.063 | +0.018 | -0.032 |
| Bias-corrected ensemble | -0.006 | +0.161 | +0.046 | +0.067 |
| Calibrated ensemble (no blend) | +0.070 | +0.168 | +0.061 | +0.100 |
| Observed-frequency prior only | +0.046 | -0.027 | +0.021 | +0.013 |
| SeasonBlend (final) | +0.103 | +0.172 | +0.072 | +0.116 |
| SeasonBlend, fully cross-validated | +0.098 | +0.158 | +0.071 | +0.109 |

**Settings**

| Variable | Window | Runs | lambda | spread | smoothing | a (N, Tropics, S) | c (N, Tropics, S) |
|---|---|---|---|---|---|---|---|
| tas | 1 | 45 (2026-01-01 to 2026-11-05) | 1.0 | 1.0 | 1.0 | 0.48, 0.68, 0.68 | 0.39, 0.32, 0.03 |
| tas | 2 | 44 (2026-01-01 to 2026-10-29) | 1.0 | 1.0 | 1.0 | 0.38, 0.60, 0.58 | 0.49, 0.39, 0.04 |
| mslp | 1 | 45 (2026-01-01 to 2026-11-05) | 1.0 | 1.0 | 2.0 | 0.88, 1.00, 0.86 | 0.00, 0.00, 0.00 |
| mslp | 2 | 44 (2026-01-01 to 2026-10-29) | 0.75 | 1.0 | 1.0 | 0.73, 0.88, 0.76 | 0.00, 0.12, 0.00 |
| pr | 1 | 45 (2026-01-01 to 2026-11-05) | 1.0 | 1.0 | 0.0 | 0.57, 0.63, 0.70 | 0.17, 0.37, 0.06 |
| pr | 2 | 44 (2026-01-01 to 2026-10-29) | 1.0 | 1.0 | 0.0 | 0.50, 0.59, 0.65 | 0.24, 0.41, 0.04 |
