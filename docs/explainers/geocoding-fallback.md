# Fallback level of the geocoder

Issue [#6](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/6), PR [#116](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/116).

Explainer for [#116](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/116), which changes the description of `geocoding_precision_propagated`.

The value is the level the geocoder ended at. Example with the DeGAUSS geocoder:

| Address given | Result | `precision` |
|---|---|---|
| 12 Elm St, Flagstaff AZ 86001 | matched on the street range | `range` |
| 12 Elm Stret, Flagstaff AZ 86001 (typo) | street not found, ZIP centroid | `zip` |
| Flagstaff AZ 86001 (no street given) | ZIP centroid | `zip` |

Rows 2 and 3 get the same value. The output has no column that says a finer match failed first, so the record cannot say it either.

## Where the handling of coarse geocodes is recorded
In the geocoding `ToolRun` step of `provenance_chain`: by default DeGAUSS returns no coordinates for `intersection`, `zip` and `city`, or for a score under its `score_threshold` argument (`run_arguments`). Persons left without a value count in `participant_coverage_pct`.

## No new slot
A boolean for "a fallback happened" would be the literal ask. None of the six reference sources records that fact, so there is nothing to fill it from.
