# SPEC — EnVar environmental-exposure microschema (TMAX + PM2.5), v0.1 draft

**Status:** draft for community review. The tier assignments below are a **strawman authored to be challenged** — see [`PLAN.md`](PLAN.md).
**Companion data:** the worked sidecars under [`tests/data/valid/`](tests/data/valid/) — a `core` → `recommended` → `ideal` gradient per variable, all passing validation — plus the `core_missing` counter-examples under [`tests/data/invalid/`](tests/data/invalid/) showing what an incomplete (invalid) record looks like.
**Scope:** TMAX (daily maximum near-surface air temperature) fully worked; PM2.5 (fine particulate matter) as a generalisation check. The general `EnvironmentalExposureRecord` frame underlies both.

Every Core element and every high-controversy element below carries a **verified** reference (PubMed / DOI / standards body). References are listed by short key inline and resolved in full in §10. Structural elements whose justification *is* a standard (units, CRS, vocabularies) cite that standard as their source of truth.

---

## 1. What this specifies

A **sidecar**: a structured metadata document that travels alongside an environmental-exposure value (or value series) emitted by an upstream tool (Amadeus, DeGAUSS, …) and consumed by a health-data layer (the OMOP common data model's `external_exposure` table, BioData Catalyst, …). The sidecar carries no protected health information (PHI); it stops at the hooks that link it to the patient data and never carries the clinical data itself.

The design goal governs every element decision:

> **A result must be reproducible from raw data plus this metadata alone — without access to the analysis pipeline.**

An element earns its place only if its absence would block reproduction, correct interpretation, or discovery. The three tiers (§3) record *how much* it blocks.

---

## 2. The data model

One exposure record composes a graph of typed objects, one module per concern. A module may be omitted when not applicable (e.g. `DerivedHeatMetric` for a non-heat variable) without breaking validation.

| Module | Concern | Cardinality |
|---|---|---|
| `EnvironmentalExposureRecord` | Top composite; identity + links to the value(s) | one per (variable, run) |
| `VariableIdentity` | What physical quantity, in what units, bound to which vocabularies | one per record |
| `DataLayout` | Column bindings from the sidecar into the companion data file (value / subject / time / uncertainty / QA columns) plus wide-vs-long orientation | one per record |
| `SpatialReference` | Native grid, CRS, extent, extraction footprint | one per record |
| `TemporalReference` | Resolution, aggregation, day-boundary convention, coverage | one per record |
| `SourceDataset` | The upstream product the values originate from | one per record |
| `ExposureModel` | Model class, equation, inputs, known biases | one per record (null for direct measurement) |
| `Uncertainty` | Per-value and aggregate uncertainty, quality flags, missing-data handling | one per record |
| `LinkageMethod` | How a gridded value is attached to a patient's location *and* clinical date (spatiotemporal trajectory resolution) | one per record; may be omitted when `subject_type` is `population_geographic_unit` |
| `ToolRun` + `ProvenanceChain` | Exact invocation + the ordered chain of upstream runs | one per record |
| `DerivedHeatMetric` | Equation variant, indoor/outdoor, percentile baseline (heat indices only) | where applicable |
| `DeliveredResource` | Identifier, version and processing level of the delivered table or file | one per record (optional) |
| `HealthLayerLinkage` + `DepositMetadata` | Health-data-layer findability hooks (OMOP, BDC, …; no single model privileged) + the subset needed to publish as a FAIR (findable, accessible, interoperable, reusable) data deposit | one per record |

Naming note: the top-level keys use **readable domain names** (`variable_identity`, `spatial_reference`, `temporal_reference`, `exposure_model`), and the schema now matches: each maps to its LinkML Microschema Profile anatomy slot (`observation_type`, `location`, `temporality`, `methodology`) via slot-level `implements`/`exact_mappings` — `instantiates` conformance does not constrain slot names. Decided 2026-07; rationale and mechanism in the schema README.

---

## 3. Tier legend

Tiers are **machine-readable annotations on the LinkML slots** (the single-source-of-truth decision in `PLAN.md` §1), so the completeness checker reads them directly and can never disagree with this document.

| Tier | Meaning | Checker behaviour |
|---|---|---|
| **Core** | The record is meaningless or non-reproducible without it. | Missing → **BLOCKING** |
| **Recommended** | Reproducible in principle without, but real reproduction needs it. | Missing → ⚠ warning |
| **Optional** | Enriches discovery / cross-linking, not reproduction. | Missing → noted, not penalised heavily |
| **Conditionally-Core** | Optional in general, **mandatory in a stated context** (e.g. derived heat metrics, percentile thresholds). | Missing *in context* → **BLOCKING** |

**Null with reason.** Every nullable element, when null, must carry a `*_missing_reason` from the controlled vocabulary: `not_provided_by_source`, `available_but_not_extracted`, `upstream_data_not_propagated`, `under_investigation`, `not_applicable`. A blank is a bug; a null-with-reason is information. (This lifts the CF `_FillValue`-with-reason pattern to the metadata layer.)

---

## 4. TMAX — worked element by element

Columns: **Element** · **Tier** · **Type / vocabulary** · **Definition & why it must be captured** · **Ref**. Example values are in [`tests/data/valid/`](tests/data/valid/).

### 4.1 `VariableIdentity`

| Element | Tier | Type / vocab | Definition & why it matters | Ref |
|---|---|---|---|---|
| `variable_name` | Core | string | The short machine name of the variable as the upstream tool emitted it (`tmax`, `tmmx`). Pure identity — locating the values in the data file is `DataLayout.value_column`'s job (§4.11), so this stays meaningful even when the file is long-format and the value column is literally named `value`. | tool |
| `variable_label` | Recommended | string | Human-readable label. Disambiguates for a reader; not machine-critical. | — |
| `standard_name` | Core | CURIE | The cross-agency identifier for the physical quantity, as a prefixed CURIE so no single naming authority is baked into the slot. Use a CF Standard Name where one exists (`CF:air_temperature`); for health-relevant quantities CF never defined (Heat Index, WBGT) mint a project term (`ENVAR:heat_index`) or reuse an ontology term. The prefix carries the authority. Without it the variable is not interoperable. | [CF] |
| `cf_cell_methods` | Conditionally-Core | CF cell_methods | How the value summarises sub-period values; `time: maximum` is what makes this *Tmax* rather than Tmean. **Mandatory for CF-based products** (`standard_name` uses the `CF:` prefix — the same context as rule 5); a non-CF product has no verbatim `cell_methods` string to preserve, and its aggregation semantics live in the required `temporal_aggregation_method`. | [CF] |
| `units_ucum` | Core | UCUM | Units in UCUM syntax (`Cel`). A number without units is uninterpretable; UCUM is what OMOP's `unit_concept_id` aligns to. There is no canonical unit per variable: the producer declares the unit of the delivered values, and a consumer who needs another unit converts. | [UCUM] |
| `units_display` | Optional | string | Pretty-printed units (`°C`). Cosmetic. | — |
| `native_units_ucum` | Recommended | UCUM | Unit the *source* stores, when it differs from `units_ucum` (gridMET stores K, the file carries Cel). Absence means "no conversion happened". Added by the reverse gap survey — all three worked pipelines lose the native unit today. | [UCUM]; survey |
| `native_value_scale_factor` / `native_value_offset` | Optional | float | CF packing decode (`physical = stored × scale + offset`; gridMET: 0.1 / 220.0). Mis-decoding gives plausible but wrong temperatures. | [CF]; survey |
| `unit_conversion_formula` | Conditionally-Core | string | The bridging math, written out (`K = stored × 0.1 + 220.0; Cel = K − 273.15`). **Mandatory once `native_units_ucum` is declared** (schema rule) — the only record of how file values relate to source bytes. | survey |
| `value_data_type` | Core | enum | `continuous_numeric` \| `categorical` \| `binary_flag` \| `count` \| `event_marker`. Tells the consumer whether to average it or count it. | EnVar |
| `spatial_extensivity` | Recommended | enum | `intensive` \| `extensive` \| `categorical`. How the variable relates to the size of the area it describes: averaged over a larger area (temperature, concentration), summed (population count, emitted mass) or given as the share of each class. About area only: a daily precipitation total is `intensive`. | EnVar (#73); [CF] §7.3 |
| `target_concept_vocabulary` | Recommended | string | The downstream health-data vocabulary `target_concept_id`/`concept_status` refer to (e.g. `omop`, `bdc`). Names the vocabulary so the schema privileges no single health-data layer. | EnVar |
| `target_concept_id` | Recommended | string (null+reason) | Concept id in `target_concept_vocabulary` (e.g. an OHDSI concept id). Ambient Tmax has **no OMOP concept today**, so this is usually null with reason — but recording the attempt matters. | [Athena] |
| `concept_status` | Core | enum | `existing` \| `existing_non_standard` \| `proposed` \| `gap` \| `not_evaluated`. Makes the vocabulary gap explicit rather than silent; a downstream system must know whether to expect a concept id. | EnVar |
| `concept_mappings` | Optional | list of CURIEs | Identifiers of the exposure the variable measures (`ECTO:0000980`, exposure to temperature of air in surroundings). Exact matches only, at most one per vocabulary; no entry when no vocabulary has the exposure. Not in this list: the material or quality exposed to (ENVO), the measured quantity (`standard_name`) and the health-data concept (`target_concept_*`). Enrichment, not needed to reproduce the value. | [ECTO] |
| `value_range_plausible_min`/`max` | Recommended | float | Physical sanity bounds (−50 / 60 °C). A cheap guard against unit-conversion and sentinel-value errors. | domain |

### 4.2 `SpatialReference`

| Element | Tier | Type / vocab | Definition & why it matters | Ref |
|---|---|---|---|---|
| `native_geometry` | Core | `Geometry` object | The geometry the source is delivered on, with the resolution that applies to it. Without it a missing resolution could be an omission or a source that has none. | EnVar |
| `native_geometry.geometry_kind` | Core | type designator | `RegularGrid` \| `IrregularGrid` \| `H3Grid` \| `VectorPolygon` \| `VectorLine` \| `VectorPoint`. Names the `Geometry` subclass; slots of the other subclasses are rejected. | EnVar |
| `native_geometry.native_spatial_resolution_m` | Conditionally-Core | number | Native grid spacing (Daymet 1000, GridMET ~4000, NARR ~32000). Exposure misclassification scales with cell size; a 32 km value at a residence means something very different from a 1 km value. **`RegularGrid` only, mandatory there**; other geometries have no single cell size in metres. | source |
| `native_geometry.h3_resolution` | Conditionally-Core | integer 0 to 15 | H3 resolution of the source's hexagons; cell area and edge length follow from it. **`H3Grid` only, mandatory there.** | [CHEL] §2.2.1 |
| `native_spatial_resolution_descriptor` | Recommended | string | Human label (`"1 km regular grid"`, `"point station"`). | source |
| `crs` | Core | EPSG / PROJ | Coordinate reference system (`EPSG:4326`). Without it the grid cannot be located on the Earth correctly. | [EPSG] |
| `vertical_level` | Optional | number | Vertical level the values were taken from: 850 (hPa), 2 (m above the ground), 72 (model layer). The same variable at two levels is two quantities; NARR air temperature at 850 hPa is not the 2 m temperature. Empty for values that belong to no single level. A file with rows at several levels names its level column in `DataLayout.vertical_level_column`. | [CF] §4.3 |
| `vertical_level_type` | Conditionally-Core | enum | `pressure` (hPa) \| `height_above_ground` (m) \| `model_level` (layer number). The kind of level, which also fixes its unit. **Mandatory when `vertical_level` or `DataLayout.vertical_level_column` is given**: MERRA-2 has a 50 hPa pressure level and a model layer 50. | [CF] §4.3 |
| `spatial_extent_bbox` / `spatial_extent_descriptor` | Recommended | array / string | Product footprint. Distinguishes "no value here" (outside extent) from "missing value". | source |
| `extraction_method` | Core | enum | `nearest_cell` \| `bilinear` \| `inverse_distance_weighted_4_nearest_cells` \| `area_weighted_polygon_mean` \| `population_weighted_mean` \| `point_station_lookup` \| `containing_unit_assignment` \| `not_extracted` \| `intersection_area_proportion` \| `raster_zonal_sum` \| `feature_density`. Attaches the source values to `target_geography_type` units, with no patient involved. The single biggest lever in turning a grid into a value for the target geography; different methods give different exposures at the same point. `containing_unit_assignment` is the case without a reduction: each record keeps its value and gets the identifier of the cell or polygon that contains it (an H3 index per row), so `h3_hex` then names the unit, and a hexagon can hold several values or none. `not_extracted` is a table delivered at the source's own unit, with nothing read off, blended, aggregated or indexed. The last three are CHEL operators (§3.4–3.5, §3.10). | EnVar; [Brokamp2018]; [CHEL] §3 |
| `extraction_buffer_m` | Recommended | number (null+reason) | Radius of a buffer applied to the product before linkage (the radius changes the value); `not_applicable` otherwise. A buffer around the residence is `linkage_buffer_radius_m`. | EnVar |
| `population_weighting_source` | Conditionally-Core | string | Population dataset and reference year used as weights (gridded population dataset or census vintage). **Mandatory for population-weighted products** — 2010 vs 2020 weights assign different exposure to the same person. | [Spangler2022] |
| `target_geography_type` | Core | enum | `point` \| `line` \| `polygon` \| `regular_grid` \| `state` \| `census_block_group` \| `census_tract` \| `zcta` \| `county` \| `h3_hex` \| `public_water_system`. The geographic unit the value is attached to; mixing point and tract values silently is a known error. `point` is any point (residence, work place, station); the role of a person's place is in `location_model` and `place_role`. `line` and `polygon` are vector features with no cell size; `regular_grid` covers metric grids, degree grids and arc-second rasters. | EnVar; C-HER metadata report §2.2.1, doi:10.2172/3451859 |
| `target_grid_cell_size_m` | Conditionally-Core | number | Cell size in metres of the target grid, one number per grid by the rule of `native_spatial_resolution_m` (larger side; nominal size in metres for a grid in degrees). **Mandatory when `target_geography_type` is `regular_grid`**: a 30 m and a 32 km cell are both `regular_grid`. | EnVar; C-HER metadata report §2.2.1, doi:10.2172/3451859 |
| `target_grid_cell_size_descriptor` | Optional | string | Exact cell size of the target grid in its own unit, e.g. "1/24 degree" or "15 arc-second". | EnVar |
| `target_geography_vintage` | Conditionally-Core | string | Edition of the boundaries the target units follow: the census year for tracts, block groups and ZCTAs (`2020`), otherwise the named release (`TIGER/Line 2022`). **Mandatory for `census_block_group`, `census_tract`, `zcta` and `county`**: a 2010 and a 2020 ZCTA can have the same code for different polygons. | EnVar |
| `spatial_aggregation_preserves` | Recommended | enum | `mean_intensity` \| `population_weighted_mean_intensity` \| `total_mass_conservation` \| `occurrence_intensity` \| `areal_coverage`. What quantity the aggregation operator *preserves* when a value is re-expressed on the target support — not the operator mechanics (that is `extraction_method`) but the invariant it holds fixed. Recording what is preserved is what makes two datasets' spatial values comparable and poolable: an area-weighted mean and a mass-conserving allocation give different numbers. Adopted from CHEL §3.10 "aggregation must match meaning". | EnVar; [CHEL] §3.10 |

### 4.3 `TemporalReference`

| Element | Tier | Type / vocab | Definition & why it matters | Ref |
|---|---|---|---|---|
| `temporal_resolution` | Core | enum | `instantaneous` \| `sub_hourly` \| `hourly` \| `three_hourly` \| `six_hourly` \| `twelve_hourly` \| `daily` \| `weekly` \| `eight_day` \| `sixteen_day` \| `monthly` \| `seasonal` \| `annual` \| `decadal` \| `irregular` \| `event_based` \| `snapshot` \| `not_applicable` (no time axis). Grain of the values in the record; the grain of the source product is `native_temporal_resolution`. Every grain finer than an hour is `sub_hourly`, with the step in `temporal_aggregation_window_seconds`. | EnVar (#44) |
| `temporal_aggregation_method` | Core | CF-aligned enum | `mean` \| `maximum` \| `minimum` \| `sum` \| `median` \| `mode` \| `percentile_<n>` \| `point_in_time`. "Daily max" and "daily mean" are different exposures with different health associations; this is the field that separates them. `point_in_time` for `snapshot` and `not_applicable` grains, which have no window. | [CF] |
| `temporal_aggregation_window_seconds` | Recommended | integer | Explicit window length (86400 for daily). Machine-checkable redundancy with `temporal_resolution`; for `sub_hourly` the only place the step is given (120 for a value every 2 minutes) and **mandatory**. It is the step between values, also for a part of the day: 86400 for a daily night mean. Left out for `irregular`, `event_based`, `snapshot` and `not_applicable`. | computed |
| **`day_boundary_convention`** | **Core** | enum | `local_midnight` \| `utc_midnight` \| `ending_1200_gmt` \| `starting_0600_gmt` \| `starting_0700_gmt` (gridMET) \| `starting_0900_gmt` \| `ending_0900_gmt` \| `starting_0900_local` \| `ending_0900_local` \| `local_standard_midnight` \| `solar_noon_centered` \| `observation_dependent`. **The single most-omitted slot in the heat literature.** Daymet uses local midnight; PRISM uses 24h-ending-1200-GMT; a "daily Tmax" depends on which window you chose, and cross-product comparison is sensitive to it. It describes the days of the values in the record: daily values a pipeline computed itself from sub-daily source data have the window the pipeline used (ERA5 hourly temperature aggregated at local midnight of each residence is `local_midnight`, and the window in UTC then differs between subjects). Values taken from a daily source product keep the window of that product. We make it Core deliberately; the workshop may downgrade it. | EnVar; [Gasparrini2015] |
| `diurnal_partition` | Optional | enum | `day` \| `evening` \| `night`. The part of the day the values cover, at any grain (a monthly mean of night values is `monthly` plus `night`). Left out when the values cover the whole 24 hours (a daily mean, the EU noise index Lden). A night that passes midnight is one value; `temporal_alignment` `start` or `end` says which date it has. | EnVar (#44) |
| `diurnal_partition_basis` | Conditionally-Core | enum | `sunrise_sunset` \| `fixed_local_hours` \| `satellite_overpass` \| `unknown`. How the parts of the day are separated, which `day_boundary_convention` does not say. **Mandatory when `diurnal_partition` is given**: night as the dark hours changes length over the year, night as fixed clock hours does not. `unknown` when the source does not state it. | EnVar (#44) |
| `diurnal_partition_hours` | Conditionally-Core | string | Local clock time of the part. **Mandatory for `diurnal_partition_basis: fixed_local_hours`**, as the hours `hh:mm-hh:mm` (`23:00-07:00`). For `satellite_overpass` the nominal local time of the observation as one time (`22:30`), optional. Not allowed with the other bases. | Directive 2002/49/EC, Annex I |
| `temporal_alignment` | Recommended | enum | `start` \| `center` \| `end` \| `interval` \| `unknown`. Where the timestamp sits in the window a value covers: an hourly value stamped 12:00 can be the hour that starts or ends then. `interval` when the label is a date, month or year. | HEW Catalog Data Model |
| `temporal_coverage_start`/`end` | Recommended | ISO 8601 | The product's full coverage. Distinguishes out-of-coverage from missing. | source |
| `extraction_window_start`/`end` | Recommended | ISO 8601 | The dates this run actually extracted. | run |
| `calendar` | Recommended | CF calendar | `gregorian` (default) \| `noleap` \| `day_360` (CF `360_day`). Matters when the source (climate-model output) uses a non-standard calendar; misalignment shifts daily values. | [CF] |
| `time_zone` | Optional | string | Time zone of the timestamps and date labels: an IANA name (`UTC`, `America/Phoenix`), a fixed offset (`-07:00`), or `local_standard_time` \| `local_civil_time` \| `local_solar_time` when each location is in its own zone. Says which local time a `local_` day boundary means. | IANA tz database; ISO 8601 |
| `temporal_sampling_interval_seconds` | Optional | integer | Time between the source values that are summarised into one value (3600 for a daily mean of hourly data). With the window it gives the number of source values per value. | EnVar |
| `native_temporal_resolution` | Optional | enum | Grain of the source product as published, same values as `temporal_resolution` (`hourly` for ERA5 hourly data). Finer than `temporal_resolution` means the pipeline computed the values, and finer than a day that it chose the day window. | EnVar |
| `native_time_zone` | Optional | string | Time zone of the timestamps of a source product finer than a day, written as in `time_zone` (`UTC` for ERA5). Differs from `time_zone` when the pipeline converted the timestamps. | IANA tz database; ISO 8601 |
| `months_covered` | Optional | list of integer | Months (1 to 12) the values cover when part of the year is left out by design (`[6, 7, 8]`). Months and not season names, which depend on the hemisphere. The step between values stays in `temporal_resolution`. | EnVar |

> **`lag_alignment_applied` was relocated to §4.8 `LinkageMethod`.** It documents how an exposure value is attached to a clinical event (a linkage concern), not an intrinsic property of the temporal grain. `day_boundary_convention` stays here — it *is* intrinsic to the data, and it is the exposure-side half of the day-boundary cross-check now completed by `clinical_date_assignment_convention` in §4.8 (validation rule §7.8).

### 4.4 `SourceDataset`

| Element | Tier | Type / vocab | Definition & why it matters | Ref |
|---|---|---|---|---|
| `source_dataset_name` | Core | string | Producer's product name (`"Daymet V4 Daily Surface Weather Data"`). | producer |
| `source_dataset_short_code` | Recommended | string | Registry key (`daymet_v4`). | community |
| `source_dataset_version` | Core | string | Product version (`"V4 R1"`). **Version differences materially change values** (e.g. ACAG V5 vs V6 PM2.5); a value without a version is not reproducible. | producer |
| `source_dataset_doi` | Recommended | DOI | Dataset DOI (`10.3334/ORNLDAAC/2129`). The durable handle for the source; Recommended only because a few products lack one. | producer |
| `source_producer_institution` | Recommended | string | `"NASA ORNL DAAC"`. | producer |
| `source_citation_apa` | Recommended | string | Full citation for attribution and retrieval. | producer |
| `source_citation_bibtex` | Optional | string | Machine-parseable citation. | producer |
| `source_license_spdx` | Recommended | SPDX | Redistribution terms (`public-domain-us-gov`, `CC-BY-4.0`). | [SPDX] |
| `source_access_url` | Recommended | URL | Stable landing page (not a rot-prone download link). | producer |
| `source_native_format` | Recommended | enum | `netcdf4_cf` \| `geotiff` \| `grib2` \| `csv_station_observations` … | producer |
| `source_homogenisation_status` | Conditionally-Core | enum (null+reason) | `homogenised` \| `not_homogenised` \| `partial`. **Mandatory for station-based products** — GHCN-D is not homogenised; using it for trend work without saying so is a known trap. | producer |
| `source_known_discontinuities` | Optional | list | Dated changes in how the source record was made that can show as a step in a long series: a change of time convention, instrument, input data or processing from a date on, or a correction or rerun of only part of the period. One entry per change, `<ISO 8601 date or period>: <what changed>` (`"1961-07-01: climatological day redefined to end at 06:00 UTC"` for Canadian principal stations). For a homogenised product only the changes the homogenisation did not remove. | producer (#13) |
| `source_acdd_attributes` | Optional | object | Passthrough of NetCDF ACDD global attributes when present. | [ACDD] |

### 4.5 `ExposureModel`

| Element | Tier | Type / vocab | Definition & why it matters | Ref |
|---|---|---|---|---|
| `exposure_model_type` | Core | enum | `direct_measurement` \| `spatial_interpolation` \| `reanalysis` \| `statistical_blend` \| `chemical_transport_model` \| `ensemble_machine_learning` \| `single_machine_learning` \| `equation_derived` \| `satellite_retrieval`. A measured value, an interpolated value, and an ML-predicted value have **different error structures** and cannot be pooled naively; this is the field that tells them apart. | EnVar; [Di2019] |
| `exposure_model_inputs` | Recommended | list | The model's input datasets/variables. Needed to trace what the value actually derives from. | producer |
| `exposure_model_spatial_detail_basis` | Optional | enum | `cell_observation` \| `finer_data_aggregated` \| `urban_form` \| `land_cover` \| `terrain` \| `coarser_data_only`. Where the differences between neighbouring cells of the product come from: an observation of each cell, finer data that were averaged, or a model, named by the most detailed kind of information about the cell it uses. Two products with the same cell size can differ in this: PRISM at 800 m is `terrain`, a PM2.5 model with land-use predictors at 1 km is `land_cover`. Read from the product documentation; left out for station data. | EnVar; Gause et al. 2026, doi:10.1007/s40572-026-00553-7 |
| `exposure_model_paper_doi` | Recommended | DOI | The methods paper (Daymet [Thornton2022]; GridMET [Abatzoglou2013]; NARR [Mesinger2006]; ERA5 [Hersbach2020]). The reproducibility anchor for *how* the value was made. | producer |
| `exposure_model_cross_validation_r2` | Recommended | number (null+reason) | Reported cross-validation R² (how well the model predicts held-out observations). The single most useful one-number quality signal for a modeled product. | producer |
| `exposure_model_known_biases` | Recommended | list | Free-text-with-optional-tag flags (e.g. Daymet warm-season warm bias; NLDAS-2 coastal Tmax underestimation). The field reviewers care about most; bites coastal and sparse-station analyses. | producer; [Xia2012] |
| `exposure_model_ensemble_member_count` | Conditionally-Core | integer (null+reason) | **Mandatory for ensemble products**; `not_applicable` for single-realisation. | producer |
| `bias_correction_applied` | Recommended | enum (null+reason) | `none` \| `quantile_mapping` \| `linear_scaling` \| `delta_method` \| `other`. Pooling bias-corrected and raw values silently mixes apples and oranges. | EnVar |

### 4.6 `DerivedHeatMetric` (conditional module — heat indices only)

Present only when the variable is a derived heat metric. For plain Tmax the module is omitted. These slots capture the methodological choices the heat-epi literature flags as the main sources of cross-study disagreement.

| Element | Tier | Type / vocab | Definition & why it matters | Ref |
|---|---|---|---|---|
| `heat_metric_family` | Core (of module) | enum | `tmax` \| `tmin` \| `tmean` \| `land_surface_temperature` \| `heat_index` \| `wbgt_outdoor` \| `wbgt_indoor` \| `utci` \| `apparent_temperature` \| `humidex` \| `heat_wave_flag` \| `consecutive_extreme_heat_days` \| `cooling_degree_days`. | EnVar |
| `equation_variant` | Conditionally-Core | enum (null+reason) | Wet-bulb globe temperature (WBGT): `liljegren_2008` \| `acsm_simplified` \| `bernard_simplified`; Heat Index (HI): `rothfusz_1990_nws` \| `steadman_1979`; Universal Thermal Climate Index (UTCI): `brode_2012_polynomial`. **Mandatory for WBGT, Heat Index and UTCI** (schema rule on `heat_metric_family`) — WBGT approximations diverge materially from the reference model (well beyond 2–3 °C in hot-humid conditions). Null with `not_applicable` for a metric that is not computed from an equation (`tmax`, `tmin`, `tmean`, `land_surface_temperature`). | [Liljegren2008]; [KongHuber2022]; [Brode2012] |
| `equation_inputs` | Conditionally-Core | list of typed refs (`EquationInput`) | Per-input references (T, RH, wind, radiation), each naming its `input_role` (CF standard name) and pointing by `input_provenance_id` to the upstream sidecar that carries that input's full spatial/temporal/model context — an index into `provenance_chain`, **not** an inline copy. **Option-B decomposition:** when inputs come from different products and diverge in resolution, day-boundary, or aggregation, each input stays a full sidecar so the divergence remains explicit and checkable (see rule 9 and `examples/scenarios/heat_index/`). Conditionally-Core: optional for single-input metrics, **mandatory for WBGT, Heat Index and UTCI**, which always have more than one input. | EnVar |
| `equation_validity_range` | Conditionally-Core | object (null) | e.g. Heat Index `{min_temperature_F: 80, min_relative_humidity_pct: 40}`. **The Rothfusz HI is undefined below ~80 °F / 40 % RH**; using it outside that range produces nonsense. **Mandatory for WBGT, Heat Index and UTCI.** | [Rothfusz1990]; [Anderson2013] |
| `indoor_outdoor` | Conditionally-Core | enum | `outdoor` \| `indoor_modeled` \| `indoor_measured` \| `mixed_unspecified`. **Mandatory for WBGT** — indoor vs outdoor changes the equation and the health interpretation. | EnVar |
| `wind_speed_measurement_height_m` | Recommended | number (null) | 2 m standard vs the 10 m reanalysis often supplies; the log-law correction affects WBGT. | producer |
| `solar_radiation_basis` | Recommended | enum (null) | `surface_downwelling_shortwave_flux` \| `mean_radiant_temperature_modeled` \| `not_available`. | producer |
| `heat_wave_threshold_definition` | Conditionally-Core | enum (null) | `absolute_<v>_<unit>` \| `percentile_<n>_local` \| `percentile_<n>_climatological` \| `nws_heat_advisory_criteria` \| `etccdi_warm_spell_duration_index`. **Mandatory for heat-wave flags** — at least seven definitions are in use and none are convertible after the fact; the definition changes which days are flagged and the mortality estimate. | EnVar; [Anderson2011]; [Zhang2011] |
| `heat_wave_min_consecutive_days` | Conditionally-Core | integer (null) | The N-consecutive-days rule (2 or 3). Changes which days qualify. | EnVar |
| `percentile_reference_period_start`/`end` | Conditionally-Core | ISO 8601 (null) | **Mandatory for percentile thresholds** — "95th percentile" over 1971–2000 vs 2000–2019 is a different threshold in a warming climate, and the delta is real. | [Anderson2011] |
| `percentile_reference_geographic_scope` | Recommended | enum (null) | `tract` \| `county` \| `climate_region` \| `state` \| `national`. | study design |
| `percentile_reference_seasonal_window` | Recommended | enum (null) | `annual` \| `warm_season_may_sep` \| `calendar_month` \| `calendar_day_window`. | study design |
| `metric_temporal_aggregation_rule` | Recommended | string (null) | How a multi-day event is stamped on days (`first_day_of_event` \| `each_day_of_event` \| `last_day_of_event`). | study design |

### 4.7 `Uncertainty`

| Element | Tier | Type / vocab | Definition & why it matters | Ref |
|---|---|---|---|---|
| `per_value_uncertainty_units_ucum` | Recommended | UCUM (null+reason) | Units of the per-value uncertainty. The column itself is bound in `DataLayout.value_uncertainty_column` (§4.11). | producer |
| `per_value_uncertainty_type` | Recommended | enum (null) | `standard_error` \| `prediction_interval_<n>_pct` \| `ensemble_std_dev` \| `monte_carlo_std_dev`. | EnVar |
| `model_aggregate_uncertainty` | Recommended | object (null) | Whole-model summary (`cv_r2`, `cv_rmse`, `reported_in`). | producer |
| `quality_flag_vocabulary` | Optional | string (null+reason) | Vocabulary of the per-value QA flags. The flag column is bound in `DataLayout.quality_flag_column` (§4.11). | producer |
| `missing_data_handling_method` | Recommended | enum (null) | `none` \| `spatiotemporal_interpolation` \| `forward_fill` \| `nearest_neighbour`. How gaps (snow-covered Daymet pixels) were filled — often invisible downstream. | producer |
| `missing_value_sentinel` | Optional | string | The stored value that means "missing" in the source files (gridMET `_FillValue` 32767; Daymet nodata −9999). The policy slot says *how* gaps were handled; this says *which number encodes a gap*. Added by the reverse gap survey. | [CF]; survey |
| `data_completeness_pct` | Recommended | number (null) | Percent of (location, date) cells with a non-missing value. | run |

### 4.8 `LinkageMethod`

The block is Conditionally-Core: required unless the record declares `subject_type: population_geographic_unit` (§4.10).

**Spatial and temporal linkage are two projections of one step.** Attaching a gridded value to a person is the resolution of the patient's spatiotemporal trajectory — *where the body was, over time* — down to the resolution the exposure data supports. Each axis carries two lossy reductions: **locating** the messy reality (address → point; clinical timestamp → date, residence/travel interval → which days) and **attaching** it to the exposure value (point → grid cell; date → exposure window). The schema has long documented the spatial axis (`geocoding_*`, `linkage_strategy`, `address_period_alignment`); the temporal twins (`clinical_date_assignment_convention`, `partial_day_attribution_rule`, `lag_alignment_applied`) are below. Critically, the Core `day_boundary_convention` (§4.3) describes only the *exposure-side* ruler; a boundary mismatch needs **both** rulers to detect, and `clinical_date_assignment_convention` supplies the clinical-side one (validation rule §7.8).

| Element | Tier | Type / vocab | Definition & why it matters | Ref |
|---|---|---|---|---|
| `linkage_strategy` | Core | enum | `point_extraction_at_location` \| `buffer_aggregation_around_location` \| `area_membership_location_in_polygon` \| `nearest_station_with_max_distance` \| `population_weighted_area_to_location`. The "linkage descriptor" the GECC/EIRENE forum names as the central gap — how a place-based value becomes a person value. | EnVar; [Brokamp2018] |
| `location_model` | Core | enum | `residence_only` \| `fixed_places` \| `person_anchored`. Where the person is taken to have been while the value applies. Always stated: a record that assumed the residence says `residence_only`. | EnVar |
| `places` / `time_at_place_basis` | Conditionally-Core | list of `LinkedPlace` / enum | **Mandatory for `location_model: fixed_places`.** `places` has one entry per place and time window; a single home entry is not written as a list. `time_at_place_basis` is `assumed_schedule` \| `self_reported` \| `measured` \| `unknown`. How the places are combined follows from the windows and `temporal_aggregation_method`. | EnVar |
| `place_role` | Conditionally-Core | enum | In each entry of `places`: `home` \| `work` \| `school` \| `childcare` \| `commute` \| `other`. **Mandatory in every entry.** An entry also takes `address_type`, `address_source` and `geocoding_precision_propagated` for the address of that place. | EnVar |
| `place_clock_hours` | Recommended | string | In each entry of `places`: local clock range `HH:MM-HH:MM`, which may cross midnight (`17:00-09:00`). Preferred over a duration, because the exposure differs by hour of the day. | EnVar |
| `place_days_of_week` / `place_hours_per_day` | Optional | integer 1 to 7 (list) / number 0 to 24 | In each entry of `places`: the ISO 8601 days of the week on which the entry holds (1 is Monday), and the hours per day when only a duration is known. | EnVar |
| `position_sampling_interval_seconds` / `position_accuracy_m` / `position_gap_rule` | Optional | number / number / string | For `location_model: person_anchored`: seconds between two recorded positions, their stated horizontal accuracy in metres, and what was done where positions are missing. | EnVar |
| `linkage_buffer_radius_m` / `linkage_buffer_aggregation_method` | Conditionally-Core | number / enum (null) | **Mandatory for buffer strategies.** | study design |
| `linkage_max_distance_to_station_m` | Conditionally-Core | number (null) | **Mandatory for nearest-station strategies** — beyond it the assignment is meaningless and should be null. | study design |
| `linkage_working_crs` | Optional | EPSG / PROJ | CRS the join actually executed in, when it differs from the native `crs` (GAIA reprojects to EPSG:5070 equal-area before its PostGIS join). Reprojection can move a point across a cell boundary, so it is a linkage hyperparameter. Added by the reverse gap survey. | [EPSG]; survey |
| `geocoding_precision_propagated` | Recommended | list of enum | `range` \| `street` \| `intersection` \| `zip` \| `city` \| `unknown`. Every level in the dataset (`[range, zip]`); the level of each row is in `DataLayout.geocoding_precision_column`. The level the geocoder ended at; the value does not say whether a finer match failed first (the DeGAUSS output has no column for that). Rural addresses geocode coarser; ignoring this gives differential exposure misclassification. | [Brokamp2018] |
| `geocoding_score_propagated` | Recommended | number (null) | The geocoder's 0–1 score, propagated so the exposure knows the precision of its anchor. | upstream |
| `geocoding_database_version` | Optional | string | Name and version or release of the reference address database the geocoder matched against (e.g. TIGER/Line Street Range Address files 2021). The geocoder tool is the `ToolRun` step in `provenance_chain`; the same address matched against another database version can get other coordinates. | upstream |
| `address_type` | Optional | enum | `physical` \| `postal` \| `both`, the codes of FHIR `Address.type`. A geocoded PO box or care-of address is not where the person lives. | [FHIR Address](https://hl7.org/fhir/R4/datatypes.html#Address) |
| `address_source` | Optional | enum | `ehr` \| `registry` \| `survey` \| `commercial_database`. The kind of record the addresses were taken from; `address_period_alignment` says how they were laid out over time. | [OMOP Type Concept](https://github.com/OHDSI/Vocabulary-v5.0/wiki/Vocab.-TYPE_CONCEPT) |
| `address_period_alignment` | Recommended | enum | `single_static_address` \| `address_history_from_emr` \| `known_travel_interval` \| `synthetic_residence_period`. How patient location-over-time was resolved — the *spatial* axis of trajectory resolution. `known_travel_interval` covers a documented trip away from the residence (the holiday case), where assuming a static address smears home-city exposure across days the patient was elsewhere. | EnVar |
| `clinical_date_assignment_convention` | Conditionally-Core | enum (null+reason) | The clinical-side mirror of `day_boundary_convention`: which timezone/boundary collapsed the clinical timestamp to the join date — `local_midnight` \| `utc_midnight` \| `source_system_local_time` \| `date_only_no_time` \| `unknown`. **Mandatory when a lagged or event-matched analysis is declared** (`lag_alignment_applied != none`); without it the Core `day_boundary_convention` cannot be checked against anything. Metadata *about the join* — never the clinical timestamp itself (the PHI line holds). | EnVar; [Gasparrini2015] |
| `partial_day_attribution_rule` | Recommended | enum (null+reason) | How boundary/transition days of a trajectory are attributed — `origin_location` \| `destination_location` \| `both_days_included` \| `excluded` \| `not_applicable`. Trip start/end and flight days otherwise attach exposure to the wrong place; the temporal partner to the spatial `known_travel_interval`. | EnVar |
| `lag_alignment_applied` | Recommended | enum (null+reason) | Whether values were already lag-aligned to a clinical event (`none` \| `lag_<n>_days` \| `distributed_lag_<min>_<max>`). Double-lagging is a silent analytic error. *Relocated here from §4.3 — it documents how a value is attached to an event (linkage), not an intrinsic temporal property.* | EnVar |
| `privacy_transformation` | Recommended | enum | `none` \| `deterministic_geographic_jitter` \| `suppression` \| `aggregation_to_coarser_unit` \| `stochastic_perturbation`. A privacy transform applied **after** the spatial join changes the recorded location of the exposure, so a downstream analyst cannot tell a faithfully-linked value from a privacy-perturbed one — a linkage-stage concern. CHEL's deterministic hex-reassignment jitter (§2.2.2, §4.1) is the motivating case. | EnVar; [CHEL] §2.2.2 |
| `privacy_transformation_note` | Recommended | string | Free-text trigger/threshold/determinism/governance for `privacy_transformation` (e.g. "reassign to largest hex in same ZIP3 when hex∩ZIP3 population ≤ 20,000; HIPAA expert determination; deterministic"). The transform name alone does not make the perturbation reproducible. | EnVar; [CHEL] §1.3, §5.5 |

### 4.9 `ToolRun` + `ProvenanceChain`

| Element | Tier | Type / vocab | Definition & why it matters | Ref |
|---|---|---|---|---|
| `tool_name` | Core | string | The tool that produced the value (`daymet`, `amadeus`). | tool |
| `tool_version` | Core | semver | Tool version. Reproducibility is impossible without knowing which tool version ran. | tool |
| `container_image_digest` | Recommended | string (null) | SHA256 of the image actually used (not just the tag). The strongest reproducibility anchor for a containerised run. | runtime |
| `run_arguments` | Recommended | object | Exact argument map at invocation. | runtime |
| `run_timestamp_utc` | Recommended | ISO 8601 | When the run started. | runtime |
| `run_environment` | Optional | object | OS, runtime, language/library versions. | runtime |
| `input_files` | Recommended | list of `InputFile` | One entry per file the run read. Many runs fuse several inputs. | runtime |
| `input_file_locator` | Recommended | string | URI, DOI or path of one input file (in `InputFile`). A hash verifies a file but does not find it. Must not disclose PHI. | runtime |
| `input_file_sha256` / `input_row_count` | Recommended | string / integer | Hash and row count of one input file (in `InputFile`), not of the run. | runtime |
| `output_file_sha256` / `output_row_count` | Recommended | string / integer | Hash and row count of the output; verify that the output is what the record claims. | runtime |
| `provenance_chain` (steps) | Recommended | ordered list | The ordered upstream runs (geocoder → daymet). Lets a consumer walk the full derivation. Patterned on W3C PROV. | [PROV] |
| `provenance_chain_terminus_type` | Recommended | enum | `raw_source_download` \| `synthetic_data` \| `pre_existing_curated_dataset`. The root of the chain. | EnVar |

### 4.10 `HealthLayerLinkage` + `DepositMetadata`

The linkage hooks privilege no single health-data model: the target is named
in `health_layer_target` rather than baked into slot names. `phi_status` is a
record-root assertion (it applies to the whole sidecar, not just linkage).

Worked examples: [`omop_gaia_daymet_tmax.yaml`](examples/scenarios/standards/omop_gaia_daymet_tmax.yaml) is translated from a GAIA/OMOP run in which `external_exposure.exposure_source_value` holds the `provenance_id` and `exposure_concept_id` holds the concept in `target_concept_id`; [`EnvironmentalExposureRecord-tmax_ideal.yaml`](tests/data/valid/EnvironmentalExposureRecord-tmax_ideal.yaml) fills both blocks, with an illustrative Zenodo DOI.

Recommended practice: deposit the input datasets, the output dataset and model outputs in a repository that assigns DOIs, such as Zenodo. `deposit_doi` holds the DOI of the deposited output, `source_dataset_doi` (§4.4) the DOI of a deposited input or model output the values come from.

| Element | Tier | Type / vocab | Definition & why it matters | Ref |
|---|---|---|---|---|
| `provenance_id` | Core | ULID/UUID | The sidecar's stable id; this is what the downstream layer's source-value field holds (for OMOP, `external_exposure.exposure_source_value`). Without it the value cannot be linked back to its metadata. | run |
| `health_layer_target` | Recommended | enum | The downstream health-data layer (`omop_external_exposure` \| `bdc` \| `other`). Names the target so `health_layer_link_field` is read against the right model. | EnVar |
| `health_layer_link_field` | Recommended | string | Which field in the target layer carries `provenance_id` (for OMOP, `exposure_source_value`). | EnVar |
| `cohort_size_anchored` | Optional | integer (null) | Distinct persons this record was extracted for. | run |
| `participant_coverage_pct` | Optional | number (null+reason) | Percent of those persons assigned at least one non-null value. Not `data_completeness_pct` (§4.7), which counts (location, date) cells. | run |
| `phi_status` | Core (record root) | enum | `no_phi` \| `aggregated_no_phi` \| `phi_present`. A safety assertion; sidecars must be PHI-free. | EnVar |
| `subject_type` | Recommended (record root) | enum | `patient` \| `cohort` \| `population_geographic_unit`. What `subject` identifies. For a public aggregate linked to no person, `subject` is the unit's code (for several units: the set, with the codes in the column named in `subject_column`), `target_geography_type` is its kind, and `linkage_method` may be omitted. Absent means person-linked. | EnVar |
| `delivered_resource` (record root) | Optional | object | The table or file a producer delivered, as opposed to the source product and the sidecar. Optional because values produced in-house have none. | EnVar |
| `resource_identifier` / `resource_identifier_scheme` | Optional | string / URI | The producer's identifier, verbatim, and the naming scheme that decodes it. Other fields are copied from the producer's metadata, not parsed from the identifier. | producer |
| `resource_version` | Optional | string | The producer's own version, independent of `source_dataset_version`: a re-registered table keeps the source version but gets a new one. | producer |
| `resource_publisher` | Optional | string | Who issued the identifier and version. | producer |
| `resource_processing_level` | Optional | enum | `raw` \| `prepared` \| `quality_controlled` \| `value_added` \| `derived` \| `modeled`. How far the producer has processed the delivered table from its source, counted from the source as published (not from the instrument, as the NASA EOSDIS levels are). One value per table; the status of single values is `value_status_column` (§4.11). The classes are C-HER's data-level categories, plus `quality_controlled` (ARM data level b1, QC checks applied), which the public C-HER list does not have. | C-HER metadata report §2.2.1, doi:10.2172/3451859; [ARM data levels](https://www.arm.gov/guidance/datause/formatting-and-file-naming-protocols) |
| `resource_processing_level_code` | Optional | string | The producer's own code for the level, verbatim (C-HER `a01`), as in `mri:processingLevel` of ISO 19115-1. It can rank tables inside a class; compare it only between tables of one producer and dataset. | producer |
| `deposit_*` (DOI, repository, license, citation, DCAT url) | Optional | mixed | The required-for-deposit subset for the published-FAIR-object case. Optional because most records never get deposited. | [SPDX]/[DOI] |
| `schema_version` | Core | string | The schema version this document targets; downstream branches on it for evolution. | EnVar |

### 4.11 `DataLayout`

The binding between the sidecar and the companion data file. `VariableIdentity`
says *what* the variable is; `DataLayout` says *where in the file* its values
live. The split matters as soon as the file is not wide-format: in long/tidy
data the value column is literally named `value` and a record's rows are
selected by a discriminator column, which identity slots cannot express.
Required at the record root — without it a consumer cannot locate the values
the sidecar describes.

| Element | Tier | Type / vocab | Definition & why it matters | Ref |
|---|---|---|---|---|
| `table_orientation` | Core | enum | `wide` \| `long`. Every other binding is read relative to the orientation; without it the bindings are uninterpretable. | EnVar |
| `value_column` | Core | string | The column carrying this record's values. The record carries no inline observation result, so this is the only pointer to the values. | EnVar |
| `variable_column` | Conditionally-Core (long) | string | The discriminator column in long format; without it the shared value column is ambiguous. | EnVar |
| `variable_key` | Conditionally-Core (long) | string | The label that selects this record's rows in `variable_column`. | EnVar |
| `subject_column` | Recommended | string | The join key back to the health-data layer. | EnVar |
| `time_column` | Recommended | string | Places each value in time for lag/window analyses. | EnVar |
| `native_value_column` | Optional | string | Binds a native-unit twin column when the file ships both (Amadeus's `value_kelvin` next to `value_celsius`) — otherwise the second column is unexplained and the cheapest conversion cross-check is hidden. Added by the reverse gap survey. | survey |
| `value_uncertainty_column` | Recommended | string (null+reason) | Binds the per-value uncertainty most pipelines silently drop. | EnVar |
| `value_uncertainty_column_missing_reason` | Optional | enum | Distinguishes "unavailable upstream" from "lost". | EnVar |
| `quality_flag_column` | Optional | string (null+reason) | CF `ancillary_variables` analogue for per-value QA flags. | [CF] |
| `quality_flag_column_missing_reason` | Optional | enum | Documents why no QA-flag column is bound. | EnVar |
| `null_semantics_column` | Recommended | string (null+reason) | Binds a per-value null-semantics indicator column drawn from `NullSemanticsEnum` (`present` \| `structural_null` \| `derived_null` \| `true_zero`). A blank or `0` is ambiguous, and the three kinds of "missing/zero" have **opposite** correct handling (drop / drop-from-denominator / keep-as-zero); conflating them biases the health-effect estimate. Bound here (mirroring `value_uncertainty_column`) because the distinction is per-value. Adopted from CHEL §4.3.3, which excludes nulls from percentile denominators for exactly this reason. | EnVar; [CHEL] §4.3.3 |
| `null_semantics_column_missing_reason` | Optional | enum | Documents why no null-kind column is bound (e.g. the producer does not distinguish null kinds). | EnVar |
| `value_status_column` | Optional | string | Binds a per-value status column drawn from `ValueStatusEnum` (`preliminary` \| `quality_controlled` \| `forecast` \| `superseded`), for files that hold values of different status for the same place and time (AirNow and AQS rows for one monitor and hour). | EnVar (#72) |
| `vertical_level_column` | Optional | string | Binds the column that holds the vertical level of each row, for files with values at several levels (`level` in an amadeus NARR extract, one row per location, date and pressure level). `SpatialReference.vertical_level_type` is then mandatory. `vertical_level` stays empty if the record describes all levels; if given, the record describes the rows of that level only. | EnVar (#105) |
| `geocoding_precision_column` | Optional | string | Binds the column that holds the geocoding precision of each row (the DeGAUSS `precision` column), for files in which persons were located at different levels. `LinkageMethod.geocoding_precision_propagated` lists the levels that occur in it. | [DeGAUSS geocoder](https://github.com/degauss-org/geocoder) (#8) |

---

## 5. PM2.5 — generalisation check (the deltas)

PM2.5 reuses the entire frame; it exercises different elements than heat does. What changes:

| Aspect | TMAX | PM2.5 | Why it matters for the schema |
|---|---|---|---|
| `standard_name` | `CF:air_temperature` | `CF:mass_concentration_of_pm2p5_ambient_aerosol_particles_in_air` (canonical units kg m⁻³; reported in UCUM `ug/m3`) | Confirms the CF + UCUM elements generalise to a mass-concentration variable. [CF-PM] |
| `exposure_model_type` | `spatial_interpolation` (Daymet) | `direct_measurement` (EPA AQS) → `ensemble_machine_learning` ([Di2019]) → `satellite_retrieval` ([vanDonkelaar2021]); also `single_machine_learning` ([Brokamp2018b]) | Exercises the model-type enum's non-interpolation branches; ML/satellite values have different error structure than monitors. |
| `temporal_aggregation_method` + averaging window | daily maximum | **daily mean vs annual mean** | The averaging window is itself a health-relevant attribute: acute (≈2-day) and chronic (annual) PM2.5 effects are distinct exposures. The schema must make daily-vs-annual explicit, not implicit. [Shi2016] |
| `day_boundary_convention` | the headline heat trap | still applies for daily PM2.5; `not_applicable` for annual means | Shows Core elements can be contextually `not_applicable` without being dropped. |
| `linkage_strategy` | point extraction | nearest-station (monitors) vs population-weighted-area (satellite/tract) | Stresses the linkage enum's station and area branches. |
| `concept_status` (vocab `omop`) | `gap` | `proposed` (PM2.5 is within the OHDSI GIS/Exposome vocabulary effort, no single canonical concept id yet) | Demonstrates the status enum spanning the gap-to-proposed range. |
| exposure concept | `ECTO:0000980` (exposure to temperature of air in surroundings) | `ECTO:7000117` (exposure to fine respirable suspended PM) | Confirms an exposure term exists for a pollutant. |

**Health-relevance anchors for PM2.5** (the "why capture this variable at all" evidence, for the workshop): foundational long-term cohorts [Dockery1993], [Pope2002]; modern large-cohort effects below current standards [Di2017]; regulatory and guideline levels [EPA-NAAQS], [WHO2021]; wildfire-smoke-specific PM2.5 as a distinct exposure [Childs2022].

The PM2.5 records (`tests/data/valid/EnvironmentalExposureRecord-pm25_{core,recommended,ideal}.yaml`) walk the same `core` → `recommended` → `ideal` completeness gradient as TMAX.

---

## 6. Controlled vocabularies

| Vocabulary | Used by | Source |
|---|---|---|
| CF Standard Names (v85+) | `standard_name` (`CF:` prefix) | external — [CF] |
| CF cell_methods | `cf_cell_methods` | external — [CF] |
| UCUM | `units_ucum` | external — [UCUM] |
| EPSG / PROJ | `crs` | external — [EPSG] |
| ECTO and other exposure vocabularies | `concept_mappings` (exposure identifiers, e.g. the `ECTO:` prefix); local terms under `ENVAR:` | external — [ECTO] |
| Health-data-layer vocabulary (OHDSI, BDC, …) | `target_concept_vocabulary`, `target_concept_id` | external — e.g. [Athena] |
| SPDX licenses | `*_license_spdx` | external — [SPDX] |
| ACDD attributes | `source_acdd_attributes` | external — [ACDD] |
| W3C PROV | `provenance_chain` modelling | external — [PROV] |
| FHIR AddressType | `address_type` | external: https://hl7.org/fhir/R4/codesystem-address-type.html |
| ETCCDI indices | `heat_wave_threshold_definition` (ETCCDI variants) | external — [Zhang2011] |
| ISO 7243 | WBGT `equation_variant` | external (paywalled; cite by id) |
| EnVar-authored enums | `exposure_model_type`, `exposure_model_spatial_detail_basis`, `extraction_method`, `day_boundary_convention`, `linkage_strategy`, `equation_variant`, `heat_metric_family`, `heat_wave_threshold_definition`, `indoor_outdoor`, `target_geography_type`, `subject_type`, `bias_correction_applied`, `concept_status`, `health_layer_target`, `clinical_date_assignment_convention`, `partial_day_attribution_rule`, `address_period_alignment`, missing-reason | EnVar — value lists in §4 |

---

## 7. Validation rules

1. Every emitted sidecar validates against the LinkML schema (via its JSON Schema export, or its SHACL export — SHACL being a shape-validation language for graph data).
2. Every null nullable element **must** carry a `*_missing_reason` from the controlled vocabulary (conditional requirement, SHACL-enforced).
3. Every controlled-vocabulary element validates against its enum / external term list; external resolution (CF, UCUM, ECTO) must work offline against a vendored term cache.
4. DOIs and IRIs must be syntactically valid; live-URL resolution is out of scope (network-fragile).
5. A `CF:`-prefixed `standard_name` + `cf_cell_methods` + `units_ucum` should be a CF-consistent triple; the validator **warns** on inconsistency (e.g. `CF:air_temperature` + `time: maximum` + `mol/mol`). The check applies only when `standard_name` uses the `CF:` prefix; locally-minted `ENVAR:` terms are exempt.
6. `provenance_chain` must be a connected directed acyclic graph (a DAG — steps link in one direction and never loop) terminating at a `provenance_chain_terminus_type` — no orphaned steps.
7. **Conditionally-Core enforcement:** when a context predicate holds (derived metric present; percentile threshold; buffer/nearest-station strategy; ensemble model; station-based source; source geometry; census target geography), the associated Conditionally-Core elements become required. *Implemented (2026-07) as LinkML class `rules` on the owning classes (JSON-Schema `if`/`then` in the export) and hard-`required` slots inside conditional blocks or type-designated subclasses (`Geometry`); see §9.*
8. **Day-boundary cross-check (declaration-consistency).** When a lagged or event-matched analysis is declared (`lag_alignment_applied != none`), `clinical_date_assignment_convention` is required (Conditionally-Core), and the checker **warns** when it is absent or names a day boundary that disagrees with `temporal_reference.day_boundary_convention` (e.g. exposure-side `local_midnight` vs clinical-side `utc_midnight`). This is a metadata-consistency check only — the clinical timestamps sit across the PHI line and are never read; the rule compares the two *declared conventions*, not the data.
9. **Cross-input consistency (multi-input derived metrics).** When `derived_heat_metric.equation_inputs` has more than one entry, the checker dereferences each `input_provenance_id` and **warns** when the referenced input sidecars disagree on `day_boundary_convention`, `temporal_aggregation_method`/window, or `native_spatial_resolution_m` — e.g. a Heat Index built from a 1 km local-midnight daily *max* temperature and a ~31 km UTC daily *mean* humidity. The divergence is permitted but must be recorded via the decomposed input sidecars (Option B), not absorbed silently into the single output value. This is the input-internal analogue of rule 8. Worked example: `examples/scenarios/heat_index/`.
10. The schema exports to LinkML's standard targets (JSON Schema, SHACL, OWL, Markdown) without error.

---

## 8. The questions for the community

For each element above, the evaluation session collects five judgements:

1. **Core?** — mandatory, or the record is meaningless.
2. **Necessary for reproducibility?** — Recommended.
3. **Nice-to-have?** — Optional.
4. **Well described?** — is the definition clear and correct?
5. **Missing?** — what belongs here that isn't.

Two assignments we most want ratified or overturned: **`day_boundary_convention` as Core**, and the **Conditionally-Core treatment of `equation_variant` / percentile-reference** (vs flatly Core).

---

## 9. Reconciliation with the existing prototype

The repository already contains a 14-module LinkML implementation (`src/linkml_microschemas_envar/schema/`). This spec was **re-derived from the source requirements** (`envar-heat-scenario-requirements.md`) and the primer, then reconciled against that prototype. Findings:

| Area | Status | Action for v0.2 |
|---|---|---|
| Module set (`VariableIdentity`, `SpatialReference`, … `DerivedHeatMetric`, `HealthLayerLinkage`) | **Match.** The prototype's modules correspond 1:1 to §2, including `DataLayout` (added when the sidecar-to-file column binding was split out of `VariableIdentity`; §4.11). | none |
| Element coverage | **Near-complete match.** The §4 elements are present in the prototype's modules (it was built from the same requirements). | spot-check a few PM2.5-stressed elements (`exposure_model_ensemble_member_count`, annual-vs-daily aggregation) are present and correctly typed |
| **Tier annotations** | **Done (v0.2).** Every slot now carries an `annotations.tier` of `core` / `recommended` / `optional` / `conditionally_core` (the §4 strawman), and the LinkML `required:` flags were aligned in both directions: only Core slots are hard-required, and every Core slot *is* hard-required, so validation and the checker's BLOCKING verdict coincide. The core-implies-required direction is enforced by a pytest invariant (`tests/test_schema.py::test_core_tier_implies_required`) over induced slots. | Completeness checker reads `annotations.tier` directly (Approach A). |
| **Health-layer de-coupling** | **Done (v0.2).** `OmopLinkage`→`HealthLayerLinkage`; `omop_concept_*`→`target_concept_*`/`concept_status`; the link field is generalised and the target named in `health_layer_target`; `phi_status` moved to the record root; the privileged `OMOP:` prefix dropped. | none — the schema now privileges no single health-data model (OMOP is one `health_layer_target` value). |
| **Reference annotations** | **Done (v0.2, first pass).** Every slot now carries a uniform documentation bundle: curated `examples` (values drawn from the ideal-tier scenario records so they stay coherent across modules), a `justification` annotation (why the slot earns its place — the per-slot version of the §4 "why it matters" column), an `explanation` annotation (plain-language, for readers with no climate/health-informatics background), and `see_also` references where a canonical external URL exists (standards chapters, dataset pages, DOIs). Conventions documented in the schema README. | The exhaustive per-claim *verified-citation* pass (PMIDs for every Recommended/Optional element) remains scheduled per PLAN §5. |
| **`cf_cell_methods` generality** | **Resolved (2026-07): stays CF-specific.** The vocabulary-neutral capture of aggregation semantics is the required `temporal_aggregation_method` enum; `cf_cell_methods` preserves the verbatim CF expression for round-tripping and the rule-5 consistency check. `cell_methods` is an expression mini-language with no cross-vocabulary equivalent, so "generalising" it would mean an unspecified free string or a home-grown grammar. Rationale recorded as a `comments:` block on the slot (envar_variable.yaml). Because it is CF-specific, its tier is `conditionally_core` (2026-07): mandatory when `standard_name` is `CF:`-prefixed (the rule-5 context), not applicable otherwise — a soft `core` would let validation pass sidecars the checker BLOCKS. | none |
| **Top-level naming** | **Resolved (readable names).** The schema now uses the readable domain names (`variable_identity`, `spatial_reference`, `temporal_reference`, `exposure_model`) at the top level, each mapped to its profile anatomy slot via slot-level `implements`/`exact_mappings` (`instantiates` does not constrain slot names). | none — decision recorded in the schema README; examples and spec now agree. |
| Example data | **Resolved.** Relocated to `tests/data/valid/` (passing `core`/`recommended`/`ideal` gradient) and `tests/data/invalid/` (`core_missing` counter-examples). Now written with the readable top-level names, matching the schema; the profile names are recorded as `aliases` on the renamed slots. `observation_result` is no longer bound at the record root (values live in the companion data file). | none. |
| Conditionally-Core as a first-class tier | **New; contexts encoded (2026-07).** The prototype/requirements treat several slots as "mandatory in context" in prose; this spec elevates that to a named tier. The context predicates now live in the schema as LinkML class `rules` (exported as JSON-Schema `if`/`then`, so plain validation enforces rule 7) plus hard-`required` slots inside conditional blocks and type-designated subclasses (2026-11, `Geometry`); the checker reads both instead of carrying its own registry. Only two cross-class contexts (`population_weighting_source`, and `vertical_level_type` when `DataLayout.vertical_level_column` is given) remain checker-evaluated, and they plus the not-machine-decidable `source_homogenisation_status` carry a `tier_context` annotation saying so. Guarded by `tests/test_schema.py::test_conditionally_core_contexts_are_single_sourced` and `::test_rule_precondition_values_are_permissible`. | none |
| **Temporal-linkage symmetry** | **New (v0.2).** Spatial and temporal linkage are two projections of one trajectory-resolution step; the prototype modelled the spatial axis but scattered the temporal one. | `lag_alignment_applied` relocated `TemporalReference`→`LinkageMethod`; added `clinical_date_assignment_convention` (the clinical-side mirror of the Core `day_boundary_convention`) and `partial_day_attribution_rule`; `address_period_alignment` extended with `known_travel_interval`; day-boundary cross-check added (§7.8). Folds in the GECC "linkage descriptor" gap on the temporal axis. |

Net: the prototype is a faithful implementation of the requirements. Of the
substantive v0.2 work, **(a) tier annotations and the health-layer
de-coupling are done**, **(b) the per-slot documentation bundle (examples +
justification + explanation + see_also first pass) is done**, and **(c) the
top-level naming decision is resolved** (readable names; still open to
workshop challenge). What remains is the exhaustive verified-citation pass
(§5) — not a structural rebuild.

---

## 10. References (verified)

Heat / temperature and methods:

- **[Gasparrini2015]** Gasparrini A, et al. Mortality risk attributable to high and low ambient temperature: a multicountry observational study. *Lancet* 2015;386(9991):369–375. PMID 26003380 · doi:10.1016/S0140-6736(14)62114-0
- **[VicedoCabrera2021]** Vicedo-Cabrera AM, et al. The burden of heat-related mortality attributable to recent human-induced climate change. *Nat Clim Chang* 2021;11:492–500. PMID 34221128 · doi:10.1038/s41558-021-01058-x
- **[Liljegren2008]** Liljegren JC, et al. Modeling the wet bulb globe temperature using standard meteorological measurements. *J Occup Environ Hyg* 2008;5(10):645–655. PMID 18668404 · doi:10.1080/15459620802310770
- **[Brode2012]** Bröde P, et al. Deriving the operational procedure for the Universal Thermal Climate Index (UTCI). *Int J Biometeorol* 2012;56(3):481–494. PMID 21626294 · doi:10.1007/s00484-011-0454-1
- **[Rothfusz1990]** Rothfusz LP. The Heat Index "Equation". NWS Southern Region Tech. Attachment SR 90-23, 1990. https://www.weather.gov/media/ffc/ta_htindx.PDF
- **[Anderson2013]** Anderson GB, Bell ML, Peng RD. Methods to calculate the heat index as an exposure metric in environmental health research. *Environ Health Perspect* 2013;121(10):1111–1119. PMID 23934704 · doi:10.1289/ehp.1206273
- **[Anderson2011]** Anderson GB, Bell ML. Heat waves in the United States: mortality risk during heat waves and effect modification by heat wave characteristics in 43 U.S. communities. *Environ Health Perspect* 2011;119(2):210–218. PMID 21084239 · doi:10.1289/ehp.1002313
- **[KongHuber2022]** Kong Q, Huber M. Explicit calculations of wet-bulb globe temperature compared with approximations and why it matters for labor productivity. *Earth's Future* 2022;10(3):e2021EF002334. doi:10.1029/2021EF002334 — *supports the "WBGT approximations diverge materially" claim; not a literal Liljegren-vs-ACSM-vs-Bernard comparison.*
- **[Foster2024]** Foster J, et al. Identifying the optimal heat exposure metric for predicting the physiological response to dry or humid heat stress. *Environ Health Perspect* 2024;132(1):017002. PMID 38214893 · doi:10.1289/EHP13733
- **[Zhang2011]** Zhang X, et al. Indices for monitoring changes in extremes based on daily temperature and precipitation data. *WIREs Clim Change* 2011;2(6):851–870. doi:10.1002/wcc.147
- **[Spangler2022]** Spangler KR, et al. Wet-bulb globe temperature, universal thermal climate index, and other heat metrics for US counties, 2000–2020. *Sci Data* 2022;9:326. doi:10.1038/s41597-022-01405-3

Data products:

- **[Thornton2022]** Thornton MM, et al. Daymet: Daily Surface Weather Data on a 1-km Grid for North America, Version 4 R1. ORNL DAAC, 2022. doi:10.3334/ORNLDAAC/2129
- **[Abatzoglou2013]** Abatzoglou JT. Development of gridded surface meteorological data for ecological applications and modelling. *Int J Climatol* 2013;33(1):121–131. doi:10.1002/joc.3413
- **[Mesinger2006]** Mesinger F, et al. North American Regional Reanalysis. *Bull Am Meteorol Soc* 2006;87(3):343–360. doi:10.1175/BAMS-87-3-343
- **[Hersbach2020]** Hersbach H, et al. The ERA5 global reanalysis. *Q J R Meteorol Soc* 2020;146(730):1999–2049. doi:10.1002/qj.3803
- **[Xia2012]** Xia Y, et al. Continental-scale water and energy flux analysis and validation for NLDAS-2, part 1. *J Geophys Res Atmos* 2012;117:D03109. doi:10.1029/2011JD016048 — *canonical NLDAS-2 forcing reference; the specific −1.48 °C coastal Tmax figure circulating in project notes is unverified.*

PM2.5:

- **[Di2019]** Di Q, et al. An ensemble-based model of PM2.5 concentration across the contiguous United States with high spatiotemporal resolution. *Environ Int* 2019;130:104909. PMID 31272018 · doi:10.1016/j.envint.2019.104909
- **[vanDonkelaar2021]** van Donkelaar A, et al. Monthly global estimates of fine particulate matter and their uncertainty. *Environ Sci Technol* 2021;55(22):15287–15300. PMID 34724610 · doi:10.1021/acs.est.1c05309 (ACAG dataset versions: https://sites.wustl.edu/acag/datasets/surface-pm2-5/)
- **[Brokamp2018b]** Brokamp C, et al. Predicting daily urban fine particulate matter concentrations using a random forest model. *Environ Sci Technol* 2018;52(7):4173–4179. PMID 29537833 · doi:10.1021/acs.est.7b05381
- **[Childs2022]** Childs ML, et al. Daily local-level estimates of ambient wildfire smoke PM2.5 for the contiguous US. *Environ Sci Technol* 2022;56(19):13607–13621. PMID 36134580 · doi:10.1021/acs.est.2c02934
- **[Dockery1993]** Dockery DW, et al. An association between air pollution and mortality in six U.S. cities. *N Engl J Med* 1993;329(24):1753–1759. PMID 8179653 · doi:10.1056/NEJM199312093292401
- **[Pope2002]** Pope CA 3rd, et al. Lung cancer, cardiopulmonary mortality, and long-term exposure to fine particulate air pollution. *JAMA* 2002;287(9):1132–1141. PMID 11879110 · doi:10.1001/jama.287.9.1132
- **[Di2017]** Di Q, et al. Air pollution and mortality in the Medicare population. *N Engl J Med* 2017;376(26):2513–2522. PMID 28657878 · doi:10.1056/NEJMoa1702747
- **[Shi2016]** Shi L, et al. Low-concentration PM2.5 and mortality: estimating acute and chronic effects in a population-based study. *Environ Health Perspect* 2016;124(1):46–52. PMID 26038801 · doi:10.1289/ehp.1409111
- **[CHEL]** CLAD Hex Environmental Linkage (CHEL), Center for Linkage and Acquisition of Data (CLAD), All of Us Research Program. Methods documentation: https://github.com/cladteam/CHEL/blob/main/Documentation.md (CHEL § numbers refer to this file) · data: https://github.com/cladteam/CHEL/tree/main/data
- **[Brokamp2018]** Brokamp C, et al. Decentralized and reproducible geocoding and characterization of community and environmental exposures for multisite studies (DeGAUSS). *J Am Med Inform Assoc* 2018;25(3):309–314. PMID 29126118 · doi:10.1093/jamia/ocx128

Standards & vocabularies:

- **[CF]** CF Standard Name Table & Conventions — https://cfconventions.org/ · **[CF-PM]** PM2.5 standard name — https://vocab.nerc.ac.uk/standard_name/mass_concentration_of_pm2p5_ambient_aerosol_particles_in_air/
- **[UCUM]** https://ucum.org/ · **[EPSG]** https://epsg.io/ · **[SPDX]** https://spdx.org/licenses/ · **[ACDD]** https://wiki.esipfed.org/Attribute_Convention_for_Data_Discovery_1-3 · **[PROV]** https://www.w3.org/TR/prov-overview/
- **[ECTO]** https://obofoundry.org/ontology/ecto.html · **[ENVO]** https://obofoundry.org/ontology/envo.html · **[LOINC]** https://loinc.org/ · **[SNOMED]** https://www.snomed.org/ · **[Athena]** https://athena.ohdsi.org/
- **[EPA-NAAQS]** US EPA NAAQS table (PM2.5 annual 9.0 µg/m³, 24-hr 35 µg/m³, 2024) — https://www.epa.gov/criteria-air-pollutants/naaqs-table · EPA AQS — https://www.epa.gov/aqs
- **[WHO2021]** WHO global air quality guidelines, 2021 (PM2.5 AQG 5 µg/m³ annual / 15 µg/m³ 24-hr) — https://iris.who.int/handle/10665/345329
