# Equation slots of a heat metric

Issue [#91](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/91), PR [#110](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/110).

Explainer for [#110](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/110), which makes the three equation slots mandatory only for heat metrics that are computed from an equation.

A daily maximum temperature has no equation. A WBGT has several, and they disagree by 2 to 3 °C for the same inputs. Before [#110](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/110) every `derived_heat_metric` had to name its equation, so this record could not be valid:

```yaml
derived_heat_metric:
  heat_metric_family: tmax
  indoor_outdoor: outdoor
  equation_variant: ???        # required, but the enum has no value for "no equation"
```

| `heat_metric_family` | Before | After |
|---|---|---|
| `heat_index`, `wbgt_outdoor`, `wbgt_indoor`, `utci` | `equation_variant`, `equation_inputs`, `equation_validity_range` required | unchanged |
| `tmax`, `tmin`, `tmean`, `land_surface_temperature` | same three required, record cannot be valid | left empty, with a reason |
| the other families (`humidex`, `heat_wave_flag`, ...) | same three required | optional |

After:

```yaml
derived_heat_metric:
  heat_metric_family: tmax
  indoor_outdoor: outdoor
  equation_variant_missing_reason: not_applicable
```

## Why a missing reason and not a new enum value
A `not_applicable` value in `EquationVariantEnum` would be a second way to say the same thing, and the checker would count it as a filled-in equation.

## The reason does not replace the equation where one is needed
A `utci` record with `equation_variant_missing_reason: not_applicable` and no `equation_variant` is still invalid and blocked. There is a test for this.

## Change in the checker
`equation_inputs` is a nested block whose own slots (`input_role`, `input_provenance_id`) are core. The checker now skips a conditionally-core nested block that is absent and not required in the context. Without that the `tmax` record above validates but the checker still blocks on the slots inside the empty block. `equation_inputs` is the only such slot, and it was always required before, so no existing record changes score.

## Not done
1. `apparent_temperature` and `humidex` are not in the rule: `EquationVariantEnum` has no humidex value and only `steadman_1979` for apparent temperature.
2. Retrieval algorithms for land surface temperature (option 2 above) belong with [#17](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/17).
