# Seasonal window of the percentile reference

Issue [#100](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/100), PR [#111](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/111).

Explainer for [#111](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/111), which makes `percentile_reference_seasonal_window` an enum.

"Hotter than the 95th percentile" needs an answer to: the 95th percentile of which days? The slot records which days of the year are pooled into the reference.

Example: daily maximum temperature in Phoenix (invented but plausible numbers), and a 38 °C day on 15 April.

| Value | Days pooled | 95th percentile | Is the 15 April day extreme? |
|---|---|---|---|
| `annual` | all days of the year | 43 °C | no |
| `warm_season_may_sep` | 1 May to 30 September | 45 °C | no (and April is outside the season) |
| `calendar_month` | the April days | 37 °C | yes |
| `calendar_day_window` | 13 to 17 April of every reference year | 36 °C | yes |

The same day is a heat day or not, depending on the window. Before [#111](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/111) the slot was a free string with three suggested values.

```yaml
derived_heat_metric:
  heat_wave_threshold_definition: etccdi_warm_spell_duration_index
  percentile_reference_seasonal_window: calendar_day_window
```

## Where the four values come from
| Value | Used by |
|---|---|
| `annual` | Excess Heat Factor (Nairn and Fawcett 2015) |
| `warm_season_may_sep` | Anderson and Bell 2011, CDC WONDER heat wave days |
| `calendar_month` | EuroHEAT (D'Ippoliti et al. 2010) |
| `calendar_day_window` | ETCCDI TX90p and WSDI, with a 5-day window |

`calendar_day_window` is new. Without it an ETCCDI warm spell record could not fill the slot.

## Not done
1. The length of the calendar-day window is not recorded (5 days for ETCCDI, other lengths exist).
2. `warm_season_may_sep` has the months in its name. A study that pools June to August has no value. A generic season with month slots is a follow-up.
3. No example or test record sets the slot.
