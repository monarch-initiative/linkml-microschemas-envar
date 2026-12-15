# Type and source of the address

Issue [#5](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/5), PR [#116](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/116).

Explainer for [#116](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/116), which adds `address_type` and `address_source`.

Two patients with the same geocoding precision can still be very different cases. Example (invented):

| Patient | Address on file | Geocodes to | `address_type` | `address_source` |
|---|---|---|---|---|
| A | 12 Elm St, Flagstaff | the house | `physical` | `ehr` |
| B | PO Box 450, Flagstaff | the post office | `postal` | `survey` |

Both get a temperature value. For B it is the temperature at the post office.

```yaml
linkage_method:
  address_type: postal
  address_source: survey
```

## Where the values come from
`address_type` has the three codes of FHIR `Address.type`: `physical`, `postal`, `both` (most home street addresses are both). `address_source` has `ehr`, `registry` and `survey`, named after the OMOP Type Concepts, and `commercial_database` for residential histories bought from a company (C-HER uses LexisNexis histories linked to cancer registries).

## The geocoding tool
Already covered before [#116](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/116): the geocoder is the `ToolRun` step in `provenance_chain`, and `geocoding_database_version` ([#53](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/53)) names the reference address database.

## Not done
1. Home or work address (FHIR `Address.use`): done later with `location_model` and `places`, see [Where the person was](location-model.md).
2. One value per record. A file that mixes address types is [#8](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/8).
