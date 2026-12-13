# Cross-check of the 10 December 2026 forecast (UtabiriBora / SeasonBlend)

Generated 2026-12-13 11:51 UTC by `python run.py crosscheck`.

## Dates

| Result | Check |
|---|---|
| PASS | initialisation Thu 10 Dec 2026 is a Thursday |
| PASS | window 1: Mon 28 Dec to Sun 03 Jan = days 19-25 |
| PASS | window 2: Mon 04 Jan to Sun 10 Jan = days 26-32 |

## Files

| Result | Check |
|---|---|
| PASS | `tas_20261210_p1_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `tas_20261210_p2_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `mslp_20261210_p1_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `mslp_20261210_p2_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `pr_20261210_p1_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `pr_20261210_p2_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |

## Does the forecast make sense?

Raw = the 101 ECMWF members counted in the official ERA5 quintiles with no correction. Tilt = expected quintile minus the middle one (-2 to +2); correlations are area-weighted (tas and pr over land, as on the leaderboard).

| Variable | Window | ENS mean - ERA5 median | Raw tilt vs final tilt (corr.) | Mean P(lowest) raw / final | Mean P(highest) raw / final | Final vs last observed week (corr.) |
|---|---|---|---|---|---|---|
| 2 m temperature | 1 | +0.17 K (inner quintile range 4.84) | +0.70 | 0.21 / 0.14 | 0.30 / 0.38 | +0.19 |
| 2 m temperature | 2 | +0.39 K (inner quintile range 4.97) | +0.64 | 0.19 / 0.13 | 0.32 / 0.38 | +0.21 |
| Mean sea level pressure | 1 | +0.15 hPa (inner quintile range 7.06) | +0.82 | 0.25 / 0.22 | 0.29 / 0.31 | +0.56 |
| Mean sea level pressure | 2 | +0.07 hPa (inner quintile range 6.80) | +0.80 | 0.28 / 0.23 | 0.29 / 0.31 | +0.56 |
| Precipitation | 1 | +2.96 mm/week (inner quintile range 16.31) | +0.70 | 0.18 / 0.20 | 0.29 / 0.21 | +0.07 |
| Precipitation | 2 | +3.15 mm/week (inner quintile range 16.41) | +0.65 | 0.18 / 0.20 | 0.29 / 0.22 | +0.18 |

Expected: ENS-minus-ERA5 differences small next to the inner quintile range (right units and grid); positive raw-vs-final correlation (calibration corrects and tempers the raw signal but does not reverse it); final mean P(lowest) and P(highest) close to how often recent observed weeks fell in those quintiles (table below); positive persistence correlations.

### How often recent observed weeks fell in the outer quintiles

Area-weighted share of the last 26 published ERA5 weeks (tas and pr over land). A 20-year climatology gives 0.20 each; the blend's prior uses these frequencies, which is why the final forecast can lean further than the raw ensemble (e.g. warmer, for the warming trend).

| Variable | Weeks | Observed P(lowest) | Observed P(highest) |
|---|---|---|---|
| 2 m temperature | 08 Jun 2026 to 30 Nov 2026 | 0.11 | 0.36 |
| Mean sea level pressure | 08 Jun 2026 to 30 Nov 2026 | 0.21 | 0.32 |
| Precipitation | 08 Jun 2026 to 30 Nov 2026 | 0.21 | 0.25 |

**Overall: all checks passed**
