# Time zone

Issue [#12](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/12), PR [#118](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/118).

Explainer for [#118](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/118), which adds `time_zone`.

`day_boundary_convention` says where a day starts. It does not say on which clock the timestamps are read. The new optional slot does.

Example: hourly ozone from US EPA AQS in Phoenix. Each row has the hour twice, as `Time Local` (local standard time) and as `Time GMT`. The row stamped 14:00 local is 21:00 GMT. A file that keeps one of the two columns has to say which one.

| the file holds | `time_zone` |
|---|---|
| AQS `Date Local`, `Time Local` | `local_standard_time` |
| ERA5 valid times | `UTC` |
| clock times of one city, with daylight saving time | `America/New_York` |
| the same offset all year | `-07:00` |
| MODIS `Day_view_time` | `local_solar_time` |

## Allowed values
- an IANA name when all values are in one zone
- a fixed offset from UTC, `+hh:mm` or `-hh:mm`
- `local_standard_time`, `local_civil_time` (daylight saving time where it is observed) or `local_solar_time` when each location is in its own zone

Abbreviations such as `MST` are rejected: several zones share them.

## Daily values
`day_boundary_convention: local_midnight` does not say whether the day follows daylight saving time. `time_zone: local_standard_time` or `local_civil_time` does.

## Not done
- No column binding in `DataLayout` for a zone that differs per row.
- `time_zone` is optional also when the day boundary is a `local_` value.
- "Seconds since epoch" from the issue text is an encoding of a timestamp and not a time zone.
