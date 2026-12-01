# Vintage of the target geography

Issue [#46](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/46), PR [#109](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/109).

Explainer for [#109](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/109), which adds `target_geography_vintage`.

Census areas are redrawn. The code of a tract, block group or ZCTA does not say which polygon a value sits on, so a record now says which edition of the boundaries its target units follow.

Example: two tables, both `target_geography_type: zcta`, both with a row for the same ZCTA code.

| Table | Boundaries | The row describes |
|---|---|---|
| PM2.5 2019, built in 2020 | 2010 Census ZCTAs | the 2010 polygon |
| PM2.5 2022, built in 2023 | 2020 Census ZCTAs | the 2020 polygon, which can cover a different area |

Joined by code they look like one series for one place. With the slot the difference is visible:

```yaml
spatial_reference:
  target_geography_type: zcta
  target_geography_vintage: "2010"
```

## What goes into the string
The census year for units drawn once per decennial census (tract, block group, ZCTA): `"2010"`, `"2020"`. Otherwise the named release: `"TIGER/Line 2022"` for counties. A bare year is ambiguous for the others: a gaiaCatalog record says "2010 tract vintage" and points at the 2019 TIGER/Line tract file (the 2019 release of 2010 tracts). Nothing checks the form of the string.

## When it is mandatory
A rule requires it when `target_geography_type` is `census_block_group`, `census_tract`, `zcta` or `county`. A record for one of these without the slot fails validation. Counties are included because county equivalents change between annual releases (Connecticut has nine since TIGER/Line 2022, eight before). Records on a point residence or on H3 hexagons do not need it.

## Is "vintage" an official word?
The Census ZCTA page does not use it and names editions by census year. The TIGER/Line technical documentation does, for a release, and the Census Geocoder API has a parameter named `vintage`. DeGAUSS has an output column `census_tract_vintage`, and CHEL uses the word for its ZIP5 polygons.

## ZIP codes and ZCTAs
The `zcta` value now says that a ZCTA is a Census Bureau polygon built from census blocks and not a USPS ZIP Code. The enum has no value for a table keyed on USPS ZIP codes ([#45](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/45)).

## Not done
1. The same question for a source published on census units (CDC tract PM2.5 on 2010 tracts, delivered on hexagons): `native_geometry` has no slot for it ([#29](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/29), [#107](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/107)).
2. No way to say "vintage unknown" other than in the string.
3. The statement above that C-HER treats ZCTA vintages as distinct spatial units is not in the public C-HER report, which has no year in its resolution codes.
