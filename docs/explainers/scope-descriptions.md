# Six questions answered in slot descriptions

Issue [#19](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/19), [#32](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/32), [#33](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/33), [#38](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/38), [#39](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/39), [#106](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/106), PR [#113](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/113).

Descriptions and SPEC.md only. No slot, enum value or tier changes.

| Issue | Slot | What the text now says |
|---|---|---|
| [#19](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/19) | `exposure_model_known_biases` | Also holds documented limits of the instrument or product (no land surface temperature under cloud for MODIS MOD11A1). No fitness flag: fitness depends on the use. |
| [#32](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/32) | `linkage_method`, `geocoding_score_propagated` | Whoever links the values to persons writes `linkage_method`. A record not yet linked has `subject_type: population_geographic_unit` and no `linkage_method`; there is no separate status slot. A geocoding score is on the geocoder's own scale. |
| [#33](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/33) | `exposure_model_cross_validation_r2`, `exposure_model_known_biases`, `model_aggregate_uncertainty`, `value_range_plausible_min` / `_max` | These are figures published for the product or model, not computed on the values of the record. The plausible range is a physical bound in `units_ucum`, not the observed range. |
| [#38](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/38) | `units_ucum`, `unit_conversion_formula` | No canonical unit per variable: the producer declares the unit of the delivered values, a consumer who needs another unit converts. The formula records a conversion already applied. |
| [#39](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/39) | `HealthLayerLinkage`, `DepositMetadata`, SPEC §4.10 | Pointers to the two worked examples that exist, and the recommendation to deposit inputs, outputs and model outputs in a repository that assigns DOIs. |
| [#106](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/106) | `native_spatial_resolution_m`, `RegularGrid` | One number per grid: the larger side for unequal sides, the producer's nominal size for a grid in degrees (gridMET: about 4000), else the larger side converted at the equator. The exact size goes in `native_spatial_resolution_descriptor`. |

## What each of these leaves open
- [#32](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/32): "linkage pending" and "never linked" are both `population_geographic_unit`.
- [#33](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/33): no slot is split into a product figure and a record figure.
- [#39](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/39): no file shows the OMOP row next to the sidecar.
- [#106](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/106) (option 1 of the issue): the second side and the size in degrees are free text only. For MERRA-2 the producer's nominal figure (about 50 km) and the equator rule (about 70 km) differ.

Also in SPEC.md: three rows named slots that do not exist (`exposure_model_uncertainty_field`, `per_value_uncertainty_field_name`, `quality_flag_field_name`); they now name the real slots and point to the column bindings in `DataLayout`. `area_membership_residence_in_polygon` said "a ZIP code" for a polygon, now ZCTA.
