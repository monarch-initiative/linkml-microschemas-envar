# Sampling interval

Issue [#14](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/14), PR [#118](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/118).

Explainer for [#118](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/118), which adds `temporal_sampling_interval_seconds`.

Two products can both be `daily` and `mean` and be built from a different number of source values. The new optional slot gives the time between the source values that go into one value.

Example: a daily mean temperature.

| built from | `temporal_sampling_interval_seconds` | source values per day |
|---|---|---|
| ERA5 hourly data | 3600 | 24 |
| four 6-hourly analyses | 21600 | 4 |
| one observation per day | 86400 | 1 |

```yaml
temporal_reference:
  temporal_resolution: daily
  temporal_aggregation_method: mean
  temporal_aggregation_window_seconds: 86400
  temporal_sampling_interval_seconds: 3600
```

## The assimilation half of the issue
No slot was added. How the source values were made is in `exposure_model_type` (`reanalysis`, `spatial_interpolation`) and `exposure_model_inputs`, gap filling in `missing_data_handling_method`.

## Seconds and not the resolution enum
The slot pairs with `temporal_aggregation_window_seconds`: window divided by interval is the "1x, 2x, 4x per day" of the issue. `TemporalResolutionEnum` has no 6-hourly value.

## A case from the evidence
gaiaCatalog has monthly PM2.5 per US county that was aggregated from daily CDC predictions: `temporal_resolution: monthly` with an interval of 86400. The catalog says so in free text only.
