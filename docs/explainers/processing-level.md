# Processing level of the delivered table

Issue [#48](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/48), PR [#124](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/124).

Explainer for [#124](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/124), which adds two optional slots on `DeliveredResource` for how far the producer has processed the delivered table, and two `extraction_method` values: one for records that were only indexed to a unit, one for tables that were not extracted at all.

C-HER delivers its 2024 state-level TIGER table with the data level `a01`:

```yaml
spatial_reference:
  extraction_method: not_extracted   # a direct pull, values at the source's own unit
delivered_resource:
  resource_processing_level: prepared
  resource_processing_level_code: a01
```

`target_geography_type` has no `state` value yet ([#45](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/45)).

| `resource_processing_level` | Meaning | C-HER codes |
|---|---|---|
| `raw` | source data imported without substantive transformation | `000` |
| `prepared` | basic quality checks or first preparation | `aXX` |
| `quality_controlled` | quality control applied to the values, nothing added (ARM data levels `b1` to `b9`) | none in the public list; `bXX` goes here |
| `value_added` | quality-controlled, with further processing or enrichment | `cXX` |
| `derived` | calculated from other tables | `dXX` |
| `modeled` | output of a model | `mXX` |

A point table of monitor readings that gets an H3 column, with no value changed:

```yaml
spatial_reference:
  extraction_method: containing_unit_assignment
```

## Level and code
- The level is one value for the whole table. The status of single values is `value_status_column`.
- The level counts from the source as published, not from the instrument as the NASA EOSDIS levels 0 to 4 do. An unchanged copy of a Level 3 product is `raw`.
- The producer's own word for the level goes into the code and is not copied into the level. gaiaCatalog has `data_level: derived` on its PM2.5 table, which was imported, had repeated geometry points removed and was reprojected (its `process_step`), with no value changed: that is `prepared` here, with `derived` as the code.
- The code is the producer's own label, copied as written. The number after the letter ranks tables inside a class. The same code can mean different things in two datasets, so compare codes only between tables of one producer and dataset.

## Not extracted, indexed or redistributed
| | What happens to the values | `extraction_method` |
|---|---|---|
| Not extracted | delivered at the unit the source published them for, nothing read off, blended, aggregated or indexed | `not_extracted` |
| Indexed | each row gets the id of the cell or polygon that contains it, values unchanged, a unit can hold several rows or none | `containing_unit_assignment` |
| Redistributed | values are blended onto the units | `area_weighted_polygon_mean`, `intersection_area_proportion` and others |

If the rows of a unit are aggregated after the indexing, that aggregation is the extraction method.

## The decisions
| Question | Decision |
|---|---|
| Where the slots live and their names | On `DeliveredResource`, as `resource_processing_level` and `resource_processing_level_code`, like the other `resource_` slots. The level describes the delivered table, not the upstream product. |
| Which levels | The five classes of the public C-HER report under neutral names, plus `quality_controlled` from the [ARM data levels](https://www.arm.gov/guidance/datause/formatting-and-file-naming-protocols) (`b1`, QC checks applied to measurements). `derived` and `modeled` overlap with `exposure_model_type`; the level describes the table, the model type the method. |
| Keep the producer's code | Yes, as optional free text. |
| Indexed only | A value of `extraction_method`, no extra slot. |
| Not extracted at all | Also a value of `extraction_method`, `not_extracted`; the slot stays Core. |

## What the reference sources have
| Slot | Support |
|---|---|
| `resource_processing_level` | full in C-HER (the data-level categories of the metadata overview, §2.2.1); partial in gaiaCatalog (a `dataProcessingLevel` term set without listed levels, and `data_level: derived` in one example); CHEL, amadeus, DeGAUSS and CDIF have no level |
| `resource_processing_level_code` | full in C-HER (the two-digit suffix); partial in gaiaCatalog (`termCode`) |
| `extraction_method: not_extracted` | partial in C-HER (the state-level TIGER resource is "a direct pull from the 2024 Census TIGER state data", said in its version notes); no value for it in the other five: CHEL, DeGAUSS, amadeus and gaiaDB always extract, CDIF records no method |

The issue text speaks of six C-HER levels with a separate quality-controlled one. The public report has five; `quality_controlled` follows the ARM `b` levels, and none of the six reference sources has a class for it.
