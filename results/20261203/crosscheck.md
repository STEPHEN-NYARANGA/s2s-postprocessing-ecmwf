# Cross-check of the 03 December 2026 forecast (UtabiriBora / SeasonBlend)

Generated 2026-12-06 12:57 UTC by `python run.py crosscheck`.

## Dates

| Result | Check |
|---|---|
| PASS | initialisation Thu 03 Dec 2026 is a Thursday |
| PASS | window 1: Mon 21 Dec to Sun 27 Dec = days 19-25 |
| PASS | window 2: Mon 28 Dec to Sun 03 Jan = days 26-32 |

## Files

| Result | Check |
|---|---|
| PASS | `tas_20261203_p1_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `tas_20261203_p2_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `mslp_20261203_p1_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `mslp_20261203_p2_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `pr_20261203_p1_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |
| PASS | `pr_20261203_p2_UtabiriBora_SeasonBlend.nc`: 5 x 121 x 240, 90N->90S, 0->358.5E, sums to 1 (range 1.000000-1.000000), no NaN, identical to the saved forecast, AI-WQ-package checks pass |

## Does the forecast make sense?

Raw = the 101 ECMWF members counted in the official ERA5 quintiles with no correction. Tilt = expected quintile minus the middle one (-2 to +2); correlations are area-weighted (tas and pr over land, as on the leaderboard).

| Variable | Window | ENS mean - ERA5 median | Raw tilt vs final tilt (corr.) | Mean P(lowest) raw / final | Mean P(highest) raw / final | Final vs last observed week (corr.) |
|---|---|---|---|---|---|---|
| 2 m temperature | 1 | +0.23 K (inner quintile range 4.72) | +0.68 | 0.22 / 0.14 | 0.28 / 0.36 | +0.34 |
| 2 m temperature | 2 | +0.20 K (inner quintile range 4.84) | +0.62 | 0.19 / 0.13 | 0.30 / 0.36 | +0.37 |
| Mean sea level pressure | 1 | +0.14 hPa (inner quintile range 6.93) | +0.85 | 0.23 / 0.20 | 0.34 / 0.37 | +0.67 |
| Mean sea level pressure | 2 | +0.17 hPa (inner quintile range 7.06) | +0.88 | 0.24 / 0.21 | 0.30 / 0.31 | +0.69 |
| Precipitation | 1 | +3.31 mm/week (inner quintile range 16.19) | +0.69 | 0.17 / 0.19 | 0.30 / 0.22 | +0.14 |
| Precipitation | 2 | +3.33 mm/week (inner quintile range 16.31) | +0.65 | 0.16 / 0.19 | 0.30 / 0.22 | +0.14 |

Expected: ENS-minus-ERA5 differences small next to the inner quintile range (right units and grid); positive raw-vs-final correlation (calibration corrects and tempers the raw signal but does not reverse it); final mean P(lowest) and P(highest) close to how often recent observed weeks fell in those quintiles (table below); positive persistence correlations.

### How often recent observed weeks fell in the outer quintiles

Area-weighted share of the last 26 published ERA5 weeks (tas and pr over land). A 20-year climatology gives 0.20 each; the blend's prior uses these frequencies, which is why the final forecast can lean further than the raw ensemble (e.g. warmer, for the warming trend).

| Variable | Weeks | Observed P(lowest) | Observed P(highest) |
|---|---|---|---|
| 2 m temperature | 01 Jun 2026 to 23 Nov 2026 | 0.11 | 0.35 |
| Mean sea level pressure | 01 Jun 2026 to 23 Nov 2026 | 0.21 | 0.32 |
| Precipitation | 01 Jun 2026 to 23 Nov 2026 | 0.21 | 0.24 |

**Overall: all checks passed**
