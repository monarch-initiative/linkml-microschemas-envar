# Column of the vertical level

Issue [#105](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/105), PR [#114](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/114).

Explainer for [#114](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/114), which adds `vertical_level_column`.

Since [#102](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/102) a record can say which level its values are from (`vertical_level: 850`, `vertical_level_type: pressure`), one level per record. A file with one row per level had no way to say which column holds the level.

Example: an amadeus NARR extract of air temperature at one site and day.

| site | date | level | air_0 |
|---|---|---|---|
| A | 2022-07-19 | 1000 | 309.2 |
| A | 2022-07-19 | 850 | 297.6 |
| A | 2022-07-19 | 500 | 266.1 |

(invented values in K)

```yaml
data_layout:
  table_orientation: wide
  value_column: air_0
  vertical_level_column: level
spatial_reference:
  vertical_level_type: pressure      # the numbers in the level column are hPa
```

## The type is mandatory with the column
850 can be hPa, metres or a model layer. A record with `vertical_level_column` and no `vertical_level_type` is blocked by the checker. The two slots are in different classes, so this is checked in `checker.py` and not by a schema rule: plain JSON Schema validation passes such a record.

## One record for all levels, or one per level
`vertical_level` empty: the record describes the rows of all levels. `vertical_level: 850` together with the column: the record describes the rows of that level only.

## Not done
Level types beyond `pressure`, `height_above_ground` and `model_level` (depth below ground, height above sea level, layer ranges). No product in scope needs them.
