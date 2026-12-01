# Grain and clock of the source product

Issue [#107](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/107), PR [#120](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/120).

Explainer for [#120](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/120), which adds `native_temporal_resolution` and `native_time_zone` (optional, on `TemporalReference`). They say how fine the source product is in time and on which clock its timestamps are.

ERA5 publishes 2 m temperature every hour, stamped in UTC. A pipeline computes one daily maximum per person in Phoenix and cuts the days at local midnight (UTC-7, no daylight saving time). Another pipeline could cut the same hours at 00:00 UTC. Both label a value `2022-07-19`:

| Days cut at | Hours in UTC | Hours in Phoenix | Value (made-up numbers) |
|---|---|---|---|
| local midnight | 07-19 07:00 to 07-20 07:00 | 07-19 00:00 to 24:00 | 42.3 °C, from 07-19 16:00 |
| 00:00 UTC | 07-19 00:00 to 07-20 00:00 | 07-18 17:00 to 07-19 17:00 | 44.1 °C, from 07-18 17:00 |

The record of the first pipeline:

```yaml
temporal_reference:
  temporal_resolution: daily                   # delivered
  day_boundary_convention: local_midnight      # delivered
  time_zone: America/Phoenix                   # delivered
  native_temporal_resolution: hourly           # source product
  native_time_zone: UTC                        # source product
  temporal_sampling_interval_seconds: 3600
```

| The record shows | From |
|---|---|
| the pipeline cut the days, not the producer | `native_temporal_resolution` finer than `temporal_resolution` |
| the pipeline converted the timestamps | `native_time_zone` differs from `time_zone` |

A record on ERA5 daily statistics has `daily` in both resolution slots and no `native_time_zone`: a daily product has its day window in `day_boundary_convention`.

## What the record said before
| Fact | In the record |
|---|---|
| The delivered days start at midnight in Phoenix | `day_boundary_convention`, `time_zone` |
| Each daily value summarises hourly values | `temporal_sampling_interval_seconds` |
| The source is ERA5 | `source_dataset` |
| The source timestamps are in UTC | nowhere |
| The pipeline cut the days, not the producer | free text in `tool_run.run_arguments` |

## Who reads the two slots
- Someone using the values needs to know which hours a daily value covers. `day_boundary_convention` and `time_zone` say that. The clock of the source adds nothing for them.
- Someone rebuilding the pipeline needs to know that the hourly stamps had to be shifted by seven hours. Without the slots they find that in the ERA5 documentation behind the DOI.
- A checker cannot use them to catch a wrong conversion: a pipeline that forgot the shift writes the same record as one that did it.

## What the reference sources do
Every source that says anything describes one clock, that of the data it hands over. None has a field for the grain or the clock of an upstream product.

| Source | What it has |
|---|---|
| amadeus, AQS | The argument `tz` of `process_aqs` picks local time or GMT for hourly data. The AQS files have both. The choice is not stored in the result. |
| amadeus, GEOS-CF | Daily values built from hourly layers are stamped midnight UTC. Source and delivered clock are the same. |
| C-HER | Temporal resolution is a code of every resource, and a derived resource links to its parents. `time_zone` is an example of a column next to the time column. |
| CDIF | `dcat:temporalResolution` of a described dataset, and a UTC offset at the end of each time value. |
| gaiaCatalog | Free text in two entries: monthly values aggregated from daily predictions, and a capture time with its zone. |
| DeGAUSS | The README says Daymet is daily. Nothing on time zones. |

## The options that were considered
| Option | New slots | Source clock in the record | Who cut the days |
|---|---|---|---|
| A. A sentence in `time_zone`: the clock of the source is a property of the product in `source_dataset` | 0 | no, looked up | free text |
| B. `native_time_zone` | 1 | yes | free text |
| C. `native_time_zone` and `native_temporal_resolution` | 2 | yes | yes |
| D. Wait for a list of steps or one record per stage ([#107](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/107), options iii and iv), where the clock is the `time_zone` of the earlier stage | 0 | later | later |

Chosen on 1 December 2026: C.

In a pipeline with one step `native_temporal_resolution` repeats `temporal_sampling_interval_seconds`. They differ with more steps: a weekly mean of daily maxima from hourly data is `hourly` and 86400.
