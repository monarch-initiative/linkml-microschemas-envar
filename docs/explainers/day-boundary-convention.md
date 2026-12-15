# Day boundary of the delivered values

Issue [#83](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/83), PR [#112](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/112).

Explainer for [#112](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/112). It changes descriptions only: `day_boundary_convention` describes the days of the values in the record, not the days of the source product.

Example: ERA5 hourly 2 m temperature (timestamps in UTC) is turned into a daily maximum per patient, with each day cut at local midnight of the patient's home. "19 July" then covers different hours for two patients:

| Patient | Local day 19 July | Same window in UTC |
|---|---|---|
| Phoenix (UTC-7) | 00:00 to 24:00 | 19 July 07:00 to 20 July 07:00 |
| Miami (UTC-4 in July) | 00:00 to 24:00 | 19 July 04:00 to 20 July 04:00 |

A UTC day would run from 17:00 on 18 July to 17:00 on 19 July in Phoenix and cut through the hottest part of the afternoon.

The record for this pipeline:

```yaml
temporal_reference:
  temporal_resolution: daily
  temporal_aggregation_method: maximum
  day_boundary_convention: local_midnight     # the pipeline's days, not the UTC hours of ERA5
spatial_reference:
  target_geography_type: point_residence
```

## What changed in the text
1. `day_boundary_convention`: daily values that a pipeline computed itself from sub-daily data have the window the pipeline used.
2. `local_midnight`: when the target is a residence, each subject has the window of the time zone of that residence, so the window in UTC differs between subjects.

## What can and cannot be recorded for this pipeline
| Fact | Slot | Expressible |
|---|---|---|
| Delivered values are daily maxima | `temporal_resolution`, `temporal_aggregation_method`, `temporal_aggregation_window_seconds` | yes |
| Delivered day boundary | `day_boundary_convention: local_midnight` | yes |
| Boundary differs between patients | `local_midnight` with `point_residence` | yes, now stated |
| Clinical side | `clinical_date_assignment_convention` | yes |
| Source was hourly | none, one resolution slot only | no ([#29](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/29), [#14](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/14)) |
| One fixed time zone for all patients | only the offsets that are enum values | partly ([#12](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/12)) |
| Whether `local_midnight` follows daylight saving time | `local_standard_midnight` says standard time, `local_midnight` does not say | partly ([#12](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/12)) |
| That the pipeline cut the days | `tool_run.run_arguments`, free text | free text only |

## No new slot
No public pipeline was found that documents the recalculation per patient: amadeus buckets sub-daily values by UTC day, DeGAUSS and GAIA join on product days. The closest is Spangler et al. 2022 (doi:10.1038/s41597-022-01405-3), who recompute days from hourly ERA5-Land in local standard time per grid cell when building the product.

## A full record where the two differ

A record where the days of the source and the days of the delivered values differ. ERA5 hourly 2 m temperature has timestamps in UTC. The pipeline computes the daily maximum per local day for residences in Phoenix (UTC-7, no daylight saving time).

What the value labelled `2022-07-19` covers:

| days cut at | hours in UTC | hours in Phoenix | value (made-up numbers) |
|---|---|---|---|
| local midnight (this record) | 07-19 07:00 to 07-20 07:00 | 07-19 00:00 to 24:00 | 42.3 °C, from 07-19 16:00 |
| 00:00 UTC (ERA5 daily statistics, or the same pipeline with `utc_midnight`) | 07-19 00:00 to 07-20 00:00 | 07-18 17:00 to 07-19 17:00 | 44.1 °C, from 07-18 17:00 |

Same source, same date label, 1.8 °C apart, and the UTC value is the heat of the afternoon before.

The temporal block of the record:

```yaml
temporal_reference:
  temporal_resolution: daily                        # delivered: one value per day
  temporal_aggregation_method: maximum              # pipeline: maximum of the hourly values
  temporal_aggregation_window_seconds: 86400        # pipeline: over 24 hours
  day_boundary_convention: local_midnight           # pipeline: the 24 hours start at midnight in Phoenix
  time_zone: America/Phoenix                        # delivered: zone of the date labels (#118)
  temporal_sampling_interval_seconds: 3600          # source: the values summarised are hourly (#118)
  temporal_coverage_start: "1940-01-01"             # source: what ERA5 covers
  temporal_coverage_end: "2024-12-31"
  extraction_window_start: "2022-07-18"             # pipeline: the days extracted
  extraction_window_end: "2022-07-20"
  calendar: gregorian
```

| fact | where it is in the record |
|---|---|
| the delivered days start at midnight in Phoenix | `day_boundary_convention`, `time_zone` |
| the source is hourly | `temporal_sampling_interval_seconds` |
| the source is ERA5 | `source_dataset` |
| the source timestamps are in UTC | nowhere |
| the pipeline cut the days itself, they are not days of a product | `tool_run.run_arguments`, free text |

The last two rows are open in [#107](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/107).

## The full record
Valid against the schema of [#118](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/118) (`time_zone` and `temporal_sampling_interval_seconds` are new there), all 35 Core slots filled.

```yaml
schema_version: "0.1"
provenance_id: "01HFA7K8R3M6XP-era5-tmax-localday"

variable_identity:
  variable_name: tmax
  variable_label: "daily maximum air temperature at 2 m"
  standard_name: CF:air_temperature
  concept_status: proposed
  cf_cell_methods: "time: maximum"                  # delivered: a maximum over time
  units_ucum: Cel
  units_display: "°C"
  value_data_type: continuous_numeric
  value_range_plausible_min: -50
  value_range_plausible_max: 60

data_layout:
  table_orientation: wide
  value_column: tmax
  time_column: date                                 # delivered: the date label of each value

spatial_reference:
  native_geometry:
    geometry_kind: RegularGrid
    native_spatial_resolution_m: 31000              # source: the ERA5 grid
  native_spatial_resolution_descriptor: "~31 km (0.25°) reanalysis grid"
  crs: "EPSG:4326"
  spatial_extent_descriptor: "global"
  extraction_method: nearest_cell
  target_geography_type: point_residence

temporal_reference:
  temporal_resolution: daily                        # delivered: one value per day
  temporal_aggregation_method: maximum              # pipeline: maximum of the hourly values
  temporal_aggregation_window_seconds: 86400        # pipeline: over 24 hours
  day_boundary_convention: local_midnight           # pipeline: the 24 hours start at midnight in Phoenix
  time_zone: America/Phoenix                        # delivered: zone of the date labels (#118)
  temporal_sampling_interval_seconds: 3600          # source: the values summarised are hourly (#118)
  temporal_coverage_start: "1940-01-01"             # source: what ERA5 covers
  temporal_coverage_end: "2024-12-31"
  extraction_window_start: "2022-07-18"             # pipeline: the days extracted
  extraction_window_end: "2022-07-20"
  calendar: gregorian

source_dataset:                                     # source: all of this block
  source_dataset_name: "ERA5 hourly data on single levels"
  source_dataset_short_code: era5
  source_dataset_doi: "10.24381/cds.adbb2d47"
  source_dataset_version: "ERA5"
  source_producer_institution: "ECMWF / Copernicus Climate Change Service (C3S)"
  source_license_spdx: "Copernicus-Licence"
  source_native_format: grib1
  source_access_url: "https://cds.climate.copernicus.eu/"

exposure_model:                                     # source: how ERA5 made its values
  exposure_model_type: reanalysis
  exposure_model_inputs:
  - "ECMWF IFS 4D-Var assimilation of multi-source observations"
  exposure_model_known_biases:
  - "coarse grid smooths the urban heat island"

linkage_method:
  linkage_strategy: point_extraction_at_location
  location_model: residence_only
  geocoding_precision_propagated: range
  geocoding_score_propagated: 0.95
  address_period_alignment: address_history_from_emr

tool_run:                                           # pipeline: the only place that says the pipeline cut the days
  tool_name: era5_extract
  tool_version: "0.4.2"
  container_image_repository: "ghcr.io/envar-org/era5-extract"
  container_image_digest: "sha256:f4e3d2c1b0a9..."
  run_arguments: '{"variable": "2m_temperature", "statistic": "daily_maximum", "day_start": "local_midnight", "time_zone": "America/Phoenix"}'
  run_timestamp_utc: "2026-05-23T14:21:09Z"
  output_file_sha256: "7a6b5c4d3e2f..."
  output_row_count: 459

provenance_chain:
  provenance_chain_terminus_type: raw_source_download
  provenance_chain_steps:
  - tool_name: geocoder
    tool_version: "3.3.0"
    run_timestamp_utc: "2026-05-23T14:02:11Z"

subject: "cohort:phoenix_aki_2022"
phi_status: no_phi
```

## Why there is no example with a daily source
A daily product has one value per day and no hours, so a pipeline cannot cut it into other days. A record built on PRISM has `ending_1200_gmt` whatever the pipeline does, and the source and the delivered values have the same days. What can differ there is the day of the clinical event the value is joined to, which is `clinical_date_assignment_convention` in `LinkageMethod`.

## Since [#120](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/120)

The clock of the source and who cut the days are recorded in `native_time_zone` and `native_temporal_resolution`: see [Grain and clock of the source product](source-clock.md).
