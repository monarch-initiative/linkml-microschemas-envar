# Months covered

Issue [#28](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/28), PR [#118](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/118).

Explainer for [#118](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/118), which adds `months_covered`.

A list of month numbers for values that leave part of the year out. Months and not season names: summer is December to February in the southern hemisphere.

| values | `temporal_resolution` | `months_covered` |
|---|---|---|
| one June to August mean per year | `annual` | `[6, 7, 8]` |
| daily series, May to September only | `daily` | `[5, 6, 7, 8, 9]` |
| one November to March mean per year | `annual` | `[11, 12, 1, 2, 3]` |
| whole year | any | left out |

Real case: the DeGAUSS greenspace EVI raster was composed from images of 10 to 25 June 2018, so `[6]`.

## Which of the two readings in the issue
The months the values cover. A flag "this variable is seasonally driven" is a property of the variable and not of a record, and was not added.

## Relation to the aggregation window
`temporal_resolution` and `temporal_aggregation_window_seconds` stay the step between values. `months_covered` says which part of each step was counted.

## Optional, not recommended
Most records cover the whole year. A recommended slot counts in the completeness of every record, so those records would show as less complete for a slot that does not apply to them.

## Not done
- A series with one value per season cannot say which months make up each season (December to February or January to March): the list would be all twelve.
- `percentile_reference_seasonal_window` keeps its own values ([#111](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/111)).
