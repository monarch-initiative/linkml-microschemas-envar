# Where the person was: location model and places

Explainer for [#130](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/130), which adds `location_model` and the slots for a list of places and for recorded positions to the linkage ([#9](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/9)).

A value linked at the home address assumes the person was at home all day. `location_model` states that assumption, and two other cases get their own slots: a list of fixed places (home and work), and positions recorded for the person.

## Three cases

Home only. No place list; the address slots of `linkage_method` describe the residence.

```yaml
linkage_method:
  linkage_strategy: point_extraction_at_location
  location_model: residence_only
  address_source: ehr
```

Home and work. Each entry of `places` has its role, its hours and its own address slots.

```yaml
linkage_method:
  linkage_strategy: point_extraction_at_location
  location_model: fixed_places
  time_at_place_basis: assumed_schedule
  places:
    - place_role: home
      place_clock_hours: "17:00-09:00"
      address_source: ehr
    - place_role: work
      place_clock_hours: "09:00-17:00"
      place_days_of_week: [1, 2, 3, 4, 5]
      address_source: survey
```

A GPS logger worn by the person.

```yaml
linkage_method:
  linkage_strategy: point_extraction_at_location
  location_model: person_anchored
  position_sampling_interval_seconds: 60
  position_accuracy_m: 10
  position_gap_rule: "gaps under 10 minutes interpolated, longer gaps assigned to the residence"
```

## The three values

| `location_model` | Meaning | Place list | Where the address slots are |
|---|---|---|---|
| `residence_only` | The person is taken to be at the residence at all times. | No | On `linkage_method` |
| `fixed_places` | The value is built from a list of places. | Yes: `places` and `time_at_place_basis` are mandatory | In each entry of `places` |
| `person_anchored` | The value follows where the person was (GPS device, phone location history, worn monitor). | No | Not used; the `position_*` slots describe the track |

An entry of `places` has `place_role` (mandatory: `home`, `work`, `school`, `childcare`, `commute`, `other`), `place_clock_hours`, `place_days_of_week`, `place_hours_per_day`, and the address slots `address_type`, `address_source` and `geocoding_precision_propagated`. `time_at_place_basis` says how the hours are known: `assumed_schedule`, `self_reported`, `measured` or `unknown`.

A record for one place that is not the home, for example a school, is `fixed_places` with one entry.

Rules reject the slots of one case in a record of another: `places` and `time_at_place_basis` with anything but `fixed_places`, and a `position_*` slot with anything but `person_anchored`. Not enforced: the address slots on `linkage_method` are for `residence_only`, and an entry of `places` should have `place_clock_hours` or `place_hours_per_day`.

## Why clock hours and not only hours per day

Exposure changes over the day. Ozone peaks in the afternoon, traffic pollution at rush hour, and the temperature at 15:00 is not the temperature at 03:00. Eight hours at work from 09:00 to 17:00 and eight hours on a night shift are the same duration and different exposures.

`place_clock_hours` is a local clock range, `09:00-17:00`. A range may cross midnight, `17:00-09:00`. `place_days_of_week` limits an entry to some days, with 1 for Monday as in ISO 8601. `place_hours_per_day` is for when only a duration is known, for example from a questionnaire that asked for the hours spent at work.

## Renamed values of `linkage_strategy`

The strategies apply to any location, so their names no longer say residence.

| Before | Now |
|---|---|
| `point_extraction_at_residence` | `point_extraction_at_location` |
| `buffer_aggregation_around_residence` | `buffer_aggregation_around_location` |
| `area_membership_residence_in_polygon` | `area_membership_location_in_polygon` |
| `population_weighted_area_to_residence` | `population_weighted_area_to_location` |
| `nearest_station_with_max_distance` | unchanged |

`target_geography_type: point_residence` became `point` later, in [#45](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/45) ([explainer](target-geography-types.md)).

## Decisions

| Question | Decision |
|---|---|
| Is the home a default? | No. `location_model` is Core, and a record that assumed the residence writes `residence_only`. It is one line. |
| Does a home-only record need a place list? | No. A list with a single home entry is not written. |
| What does `person_anchored` cover? | GPS devices, phone location history and monitors worn on the body. |
| Clock hours or hours per day? | Clock hours are preferred (Recommended). Hours per day is the fallback (Optional). |
| Is there a slot for how the places are combined? | No. It follows from the windows of the entries and from `temporal_aggregation_method`. |
| Can the location method differ by row? | Yes, but the record does not go per row ([#8](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/8)). It lists every geocode level, and a data column holds the level of each row. |

## Several geocode levels in one dataset

Raised at the ESIP Geodata 4 Health breakout ([#8](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/8)): in one dataset most persons are placed by a precise geocode and the rest only by the centroid of their ZIP code. A record stays one per dataset. `geocoding_precision_propagated` lists every level that occurs, and `DataLayout.geocoding_precision_column` names the column with the level of each row. The DeGAUSS geocoder writes that column as `precision`.

```yaml
data_layout:
  table_orientation: wide
  value_column: tmax
  geocoding_precision_column: precision
linkage_method:
  linkage_strategy: point_extraction_at_location
  location_model: residence_only
  geocoding_precision_propagated: [range, zip]
```

By default DeGAUSS returns no coordinates for `zip`, `intersection` and `city` geocodes. A file with `zip` rows that have values comes from a geocoder run with the `score_threshold` argument `all`, which the geocoding step in `provenance_chain` records in `run_arguments`. DeGAUSS has no rooftop level; its finest level is `range`, a point interpolated along the address range of the street segment.

`geocoding_precision_propagated` was a single value before and is now a list: records write `[range]` where they wrote `range`.

## What is not known

None of the reference sources is known to deliver work addresses or position tracks. The place list and the `position_*` slots are designed from use cases, not from a file. The closest thing in the sources is the `location_history` table of OMOP and gaiaDB, which has one row per person, location and date range with a relationship type; it has dates and no hours of the day.
