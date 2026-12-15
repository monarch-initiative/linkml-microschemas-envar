# Parts of the day and new time grains

Issue [#44](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/44), PR [#123](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/123).

Explainer for [#123](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/123), which adds eleven grains to `temporal_resolution` and three slots on `TemporalReference` for values that cover only part of the day.

MOD11A1 has a land surface temperature for the day observation and one for the night observation. A monthly mean of the night values:

```yaml
temporal_reference:
  temporal_resolution: monthly
  temporal_aggregation_method: mean
  diurnal_partition: night
  diurnal_partition_basis: satellite_overpass
  diurnal_partition_hours: "22:30"
```

Night-time road noise under the EU noise directive, in a member state that starts the day at 06:00:

```yaml
temporal_reference:
  temporal_resolution: annual
  diurnal_partition: night
  diurnal_partition_basis: fixed_local_hours
  diurnal_partition_hours: "22:00-06:00"
```

| Slot | Says | Tier |
|---|---|---|
| `diurnal_partition` | `day`, `evening` or `night`. Left out when the values cover the whole 24 hours | optional |
| `diurnal_partition_basis` | how the parts of the day are separated: `sunrise_sunset`, `fixed_local_hours`, `satellite_overpass`, `unknown` | required once a partition is given |
| `diurnal_partition_hours` | for `fixed_local_hours` the clock hours, written `23:00-07:00`; for `satellite_overpass` the nominal local time of the observation, written `22:30` | required for `fixed_local_hours`, optional for `satellite_overpass`, not allowed otherwise |

The grain and the part of the day are separate slots: there is no `monthly_night` grain.

## A night that passes midnight
A night of 23:00 to 07:00 is one value, not two pieces cut at midnight. Two slots keep their meaning:

| Slot | For a daily night mean |
|---|---|
| `temporal_aggregation_window_seconds` | 86400: the step between two values, not the length of the night |
| `temporal_alignment` | `start` when the date of the value is the one on which the night begins, `end` when it is the one on which it ends |

`day_boundary_convention` does not answer the second question: it says where a 24-hour day starts, and the night is not a piece of that day.

## The new grains
| Value | Meaning | Example |
|---|---|---|
| `sub_hourly` | more than one value per hour at a fixed step | a sensor every 2 minutes; GOES-R ABI every 5 or 10 minutes |
| `six_hourly`, `twelve_hourly` | one value per 6 or 12 hours | |
| `weekly` | one value per week | C-HER code `W00` |
| `eight_day`, `sixteen_day` | one value per 8 or 16 days | MODIS MOD11A2 and MOD13A2, as listed in the amadeus MODIS vignette |
| `decadal` | one value per ten years | US decennial census |
| `irregular` | intervals that are not fixed | C-HER code `IRR` |
| `event_based` | one value per event, none between events | MTBS, one record per large fire |
| `snapshot` | one state at a single time, no series | C-HER code `SNP` |
| `not_applicable` | the table has no time axis | C-HER code `000` |

`sub_hourly` is one value for every grain below an hour. The step is in `temporal_aggregation_window_seconds`, which is required for it: 120 for a value every 2 minutes.

`weekly` does not say where the week starts (ISO Monday, MMWR Sunday, a rolling 7 days).

`instantaneous` is for instants whose step is not stated. A spot reading every hour is `hourly` with `temporal_aggregation_method: point_in_time`.

`temporal_aggregation_window_seconds` is left out for `irregular`, `event_based`, `snapshot` and `not_applicable`, which have no fixed window. A `snapshot` and a table with no time axis use `temporal_aggregation_method: point_in_time`.

`native_temporal_resolution` uses the same list, so a source product can be `eight_day` too.

## The decisions
| Question | Decision |
|---|---|
| Is the basis required once a partition is given? | Yes, by a rule in the schema. `unknown` is an allowed answer when the source does not say. |
| Grains below one hour | One value `sub_hourly`, with the step in seconds. No `minutely` or `secondly`. |
| `evening` and `day_and_night` | `evening` is added: Directive 2002/49/EC splits the day into day, evening and night. There is no `day_and_night`: a value over the whole 24 hours, such as a daily mean or the noise index Lden, leaves the slot empty. |
| Clock hours of `fixed_local_hours` | `diurnal_partition_hours`, required for that basis: the directive sets 23:00 to 07:00 as the default night and leaves the start of the day to the member state, so two Lnight values can cover different hours. The slot is not `recommended`, because a recommended slot counts in the completeness of every record, also those with no part of the day. |
| Time of a satellite observation | The same slot, as one local time. MOD11A1 on Terra observes at about 10:30 and 22:30, MYD11A1 on Aqua at about 13:30 and 01:30. |

## What the reference sources have
| Slot | Support |
|---|---|
| `diurnal_partition` | partial in amadeus (subdataset `MOD11A1.LST_Night_1km`) and in gaiaCatalog (the entry "2023 Miami-Dade VIIRS Nighttime Lights") |
| `diurnal_partition_basis` | none. gaiaCatalog and amadeus give the time of a satellite observation without saying that it separates day from night |
| `diurnal_partition_hours` | partial in gaiaCatalog (a Landsat entry that states the capture time) and in amadeus (the MOD11A1 layers `Day_view_time` and `Night_view_time`), both for the time of an observation. No source has the hours of a fixed part of the day; that part follows Directive 2002/49/EC |

## Not in this change
- 6-monthly grains and grains longer than ten years: no primary source found.
- Enforced by rules: a part needs a basis and a basis a part; `fixed_local_hours` needs the hours as a range; hours are only accepted with `fixed_local_hours` or `satellite_overpass`; `sub_hourly` needs the window.
- Not enforced, the descriptions say it: a part of the day with `not_applicable`; a method other than `point_in_time` or a window with `snapshot` or `not_applicable`; a window with `irregular` or `event_based`.
