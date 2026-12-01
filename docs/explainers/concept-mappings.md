# Exposure concepts

Issue [#77](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/77), PR [#119](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/119).

`concept_mappings` holds only identifiers of the exposure the variable measures.

```yaml
variable_identity:
  variable_name: tmax
  standard_name: CF:air_temperature
  cf_cell_methods: "time: maximum"
  concept_mappings:
    - ECTO:0000980   # exposure to temperature of air in surroundings
```

- Exact matches only, at most one per vocabulary. No entry when no vocabulary has the exposure.
- The term names the exposure and not the statistic: the daily maximum is in `cf_cell_methods` and the temporal slots.
- Removed from the description and the examples: ENVO terms for the material or quality, a CF standard name URI (`standard_name` has it) and LOINC / SNOMED codes (`target_concept_*` is the health-data binding).
- `ECTO:0000012` in the examples, SPEC and slides does not exist in ECTO. Replaced with `ECTO:0000980`.
- With one kind of term and one predicate, neither typed slots nor a kind per row in SSSOM is needed.
- The slot keeps its name.

Not done: no slot for the ENVO material or quality (I-ADOPT object and matrix, [#2](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/2)). No check that an entry is an exposure term: the slot is open to any vocabulary ([#41](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/41)).

## Open point

I am mildly uncertain that the exposure concept can be separated from the measurement concept in many cases.
