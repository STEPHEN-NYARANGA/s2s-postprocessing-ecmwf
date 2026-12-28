# Notes on the 17 December 2026 initialisation

- **What ECMWF received on 22 December:** all ten files of both models by email, as a late submission (`submission/` and `tropics/`).
  The official quintile boundaries for the week of 11 January 2027 were not available to us when the files were made, so
  SeasonBlend used stand-ins for window 2: 20-year quintiles built from ERA5 (Copernicus) for temperature and precipitation,
  and the official boundaries of 12 January 2026 for pressure. Window 1 used the official boundaries.
- **Corrected SeasonBlend files, emailed on 27 December:** `corrected_20261227/` has the same six files rebuilt with the
  official boundaries. They use only observed weeks that ended before 17 December 2026 (the last is 7 to 13 December).
  In its `crosscheck.md`, the last table and the "last observed week" column also include the week of 14 December. They are
  checks made afterwards and are not used in the forecast.
- ECMWF has not confirmed yet that the corrected files replace the first ones.
