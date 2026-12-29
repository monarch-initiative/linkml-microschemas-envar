# Spatial extensivity

Issue [#73](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/73), PR [#101](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/101).

Explainer for [#101](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/101), which added `spatial_extensivity`.

Each variable now says what happens to its numbers when two areas are put together. Two census tracts of the same size, merged into one (invented numbers, real NLCD codes):

| Variable | Tract A | Tract B | Merged | `spatial_extensivity` |
|---|---|---|---|---|
| Population count | 4,000 | 2,000 | 6,000 (add up) | `extensive` |
| Annual mean PM2.5 | 9 µg/m³ | 13 µg/m³ | 11 µg/m³ (average) | `intensive` |
| Dominant NLCD class | 22 developed | 52 shrub | 50% / 50% (share of each class) | `categorical` |

Averaging the population gives 3,000. Adding the PM2.5 gives 22 µg/m³. Averaging the NLCD codes gives 37, which is not a class.

```yaml
variable_identity:
  variable_name: pm25_annual_mean
  value_data_type: continuous_numeric
  spatial_extensivity: intensive
```

## Why the name says "spatial"
A daily precipitation total of 10 mm: two neighbouring grid cells with 10 mm each got 10 mm together, so over area it is averaged (`intensive`). Two days with 10 mm each give 20 mm, so over time it adds up. The slot only answers the area question. The time side is in `temporal_aggregation_method` and `cf_cell_methods`. CF §7.3 scopes the two words the same way ("with respect to the specified dimension").

## It describes the column in the file, not the product it came from
The NLCD raster is `categorical`. "Share of developed area within 500 m of the home = 0.62" is `intensive`. The slot is filled for what is in the companion data file, like `units_ucum`.

## What it does not do yet
People living within 500 m of a home, from a gridded population count, aggregated with a mean:

```yaml
variable_identity:
  variable_name: population_within_500m
  value_data_type: count
  spatial_extensivity: extensive
linkage_method:
  linkage_strategy: buffer_aggregation_around_location
  location_model: residence_only
  linkage_buffer_radius_m: 500
  linkage_buffer_aggregation_method: mean
```

This validates. The value is the mean number of people per grid cell near the home, not the number of people within 500 m. The record now shows the contradiction (`extensive` with `mean`), but nothing checks it. That is [#104](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/104).

## Open points
1. Yes/no variables (a heat wave day flag): `categorical` or `intensive`? The schema does not say.
2. "Ranks are intensive, ordered classes are categorical" is in the description of [#101](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/101) only, not in the enum text.
3. No example or test record uses `extensive` or `categorical`.
4. `value_data_type: continuous_numeric` with `spatial_extensivity: categorical` validates (rule sketched in [#104](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/104)).
5. No reference source has this as a field. The three values are the ones tobler `area_interpolate` asks for (sf `st_interpolate_aw` asks extensive yes/no), and amadeus has the distinction on its list for version 3 ([NIEHS/amadeus#249](https://github.com/NIEHS/amadeus/issues/249)).
