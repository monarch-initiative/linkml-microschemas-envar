# Known discontinuities of the source

Issue [#13](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/13), PR [#117](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/117).

Explainer for [#117](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/117), which adds `source_known_discontinuities`.

A long record is not made the same way from start to end. When the way of measuring changes on a known date, the numbers can step on that date with no change in the environment. The new optional slot lists those dates for the source dataset.

Example: daily minimum temperature at Canadian principal stations. Until 30 June 1961 the day of the minimum ended at 00:00 UTC, from 1 July 1961 at 06:00 UTC. Minimum temperatures are colder from that date on, for no reason other than the convention (Vincent et al. 2020, doi:10.1080/07055900.2020.1765728).

```yaml
source_dataset:
  source_known_discontinuities:
  - "1961-07-01: climatological day redefined to end at 06:00 UTC; cold bias in minimum temperature from this date"
```

## What is listed and what is not
Listed: a change of time convention, instrument, input data or processing from a date on, and a correction or rerun of part of the period (ERA5: the years 2000 to 2006 were rerun as ERA5.1 for a cold bias in the lower stratosphere).

Not listed: a change that a new version applies to the whole period. `source_dataset_version` says which version was used. For a homogenised product (`source_homogenisation_status`) only the changes the homogenisation did not remove.

## Form of an entry
A string: date or period in ISO 8601, a colon, what changed. No class with a date slot and no pattern check, so the date is not machine-readable.

## Not found
The example in the issue of a reanalysis that switched its day boundary has no documented case I could find.
