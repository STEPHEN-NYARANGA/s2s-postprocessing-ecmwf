# Cross-check of the 17 December 2026 forecast (UtabiriBora / SeasonBlend)

Generated 2026-12-27 04:46 UTC by `python run.py crosscheck`.

## Dates

| Result | Check |
|---|---|
| PASS | initialisation Thu 17 Dec 2026 is a Thursday |
| PASS | window 1: Mon 04 Jan to Sun 10 Jan = days 19-25 |
| PASS | window 2: Mon 11 Jan to Sun 17 Jan = days 26-32 |

## Files

| Result | Check |
|---|---|
| PASS | `tas_20261217_p1_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `tas_20261217_p2_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `mslp_20261217_p1_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `mslp_20261217_p2_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `pr_20261217_p1_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `pr_20261217_p2_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |

## Does the forecast make sense?

Raw = the 101 ECMWF members counted in the official ERA5 quintiles with no correction. Tilt = expected quintile minus the middle one (-2 to +2); correlations are area-weighted (tas and pr over land, as on the leaderboard).

| Variable | Window | ENS mean - ERA5 median | Raw tilt vs final tilt (corr.) | Mean P(lowest) raw / final | Mean P(highest) raw / final | Final vs last observed week (corr.) |
|---|---|---|---|---|---|---|
| 2 m temperature | 1 | +0.83 K (inner quintile range 4.97) | +0.64 | 0.16 / 0.11 | 0.34 / 0.40 | +0.50 |
| 2 m temperature | 2 | +0.60 K (inner quintile range 4.79) | +0.61 | 0.17 / 0.12 | 0.33 / 0.38 | +0.48 |
| Mean sea level pressure | 1 | +0.01 hPa (inner quintile range 6.80) | +0.84 | 0.28 / 0.23 | 0.27 / 0.29 | +0.56 |
| Mean sea level pressure | 2 | +0.03 hPa (inner quintile range 6.78) | +0.84 | 0.29 / 0.24 | 0.28 / 0.29 | +0.56 |
| Precipitation | 1 | +3.27 mm/week (inner quintile range 16.41) | +0.71 | 0.17 / 0.19 | 0.30 / 0.22 | +0.18 |
| Precipitation | 2 | +3.41 mm/week (inner quintile range 16.24) | +0.67 | 0.17 / 0.19 | 0.29 / 0.22 | +0.20 |

Expected: ENS-minus-ERA5 differences small next to the inner quintile range (right units and grid); positive raw-vs-final correlation (calibration corrects and tempers the raw signal but does not reverse it); final mean P(lowest) and P(highest) close to how often recent observed weeks fell in those quintiles (table below); positive persistence correlations.

### How often recent observed weeks fell in the outer quintiles

Area-weighted share of the last 26 published ERA5 weeks (tas and pr over land). A 20-year climatology gives 0.20 each; the blend's prior uses these frequencies, which is why the final forecast can lean further than the raw ensemble (e.g. warmer, for the warming trend).

| Variable | Weeks | Observed P(lowest) | Observed P(highest) |
|---|---|---|---|
| 2 m temperature | 22 Jun 2026 to 14 Dec 2026 | 0.11 | 0.36 |
| Mean sea level pressure | 22 Jun 2026 to 14 Dec 2026 | 0.22 | 0.32 |
| Precipitation | 22 Jun 2026 to 14 Dec 2026 | 0.21 | 0.25 |

**Overall: all checks passed**
