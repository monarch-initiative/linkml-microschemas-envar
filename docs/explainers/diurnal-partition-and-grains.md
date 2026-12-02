# Parts of the day and new time grains

Issue [#44](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/44), PR [#123](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/123).

Explainer for the change that closes this issue. `temporal_resolution` gets eleven more grains, and three new slots on `TemporalReference` say when the values cover only part of the day.

MOD11A1 has a land surface temperature for the day observation and one for the night observation. A monthly mean of the night values:

```yaml
temporal_reference:
  temporal_resolution: monthly
  temporal_aggregation_method: mean
  diurnal_partition: night
  diurnal_partition_basis: satellite_overpass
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
| `diurnal_partition_hours` | the clock hours, written `23:00-07:00` | optional, for `fixed_local_hours` |

The grain and the part of the day are separate slots: there is no `monthly_night` grain.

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

`sub_hourly` is one value for every grain below an hour. The step is in `temporal_aggregation_window_seconds`: 120 for a value every 2 minutes.

`temporal_aggregation_window_seconds` is left out for `irregular`, `event_based`, `snapshot` and `not_applicable`, which have no fixed window. A `snapshot` and a table with no time axis use `temporal_aggregation_method: point_in_time`.

`native_temporal_resolution` uses the same list, so a source product can be `eight_day` too.

## The decisions
| Question | Decision |
|---|---|
| Is the basis required once a partition is given? | Yes, by a rule in the schema. `unknown` is an allowed answer when the source does not say. |
| Grains below one hour | One value `sub_hourly`, with the step in seconds. No `minutely` or `secondly`. |
| `evening` and `day_and_night` | `evening` is added: Directive 2002/49/EC splits the day into day, evening and night. There is no `day_and_night`: a value over the whole 24 hours, such as a daily mean or the noise index Lden, leaves the slot empty. |
| Clock hours of `fixed_local_hours` | An optional slot, `diurnal_partition_hours`. The directive sets 23:00 to 07:00 as the default night and leaves the start of the day to the member state. |

## What the reference sources have
| Slot | Support |
|---|---|
| `diurnal_partition` | partial in amadeus (subdataset `MOD11A1.LST_Night_1km`) and in gaiaCatalog (the entry "2023 Miami-Dade VIIRS Nighttime Lights") |
| `diurnal_partition_basis` | partial in gaiaCatalog (a Landsat entry that states the capture time) |
| `diurnal_partition_hours` | none of the six sources has such a field. The slot follows Directive 2002/49/EC |

## Not in this change
- 6-monthly grains and grains longer than ten years: no primary source found.
- No rule ties `diurnal_partition_hours` to `fixed_local_hours`. The description says what it is for.
