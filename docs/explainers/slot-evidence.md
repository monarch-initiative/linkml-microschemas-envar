# Slot evidence

Every slot has a record of which reference sources hold the same information. Each record points at a public document, and `just check-evidence` checks that the quoted text or field is there. The evidence is in side files in `src/linkml_microschemas_envar/evidence/`, not in the schema. Design: `specs/2026-11-25-slot-evidence-design.md`.

The six sources are C-HER, amadeus, DeGAUSS, OMOP / GAIA, CHEL and CODATA (DDI-CDI and CDIF).

## One slot, six sources

`temporal_resolution` says how often there is a value.

| Source | Match | What the source has |
|---|---|---|
| C-HER | full | "Temporal resolution is the frequency or granularity". A coded field of every resource (`A00` annual, `M00` monthly, `W00` weekly). Metadata Overview, §2.2.1, p. 8 |
| amadeus | full | "Temporal resolution: daily; each download is an annual NetCDF file for one variable." gridMET vignette |
| DeGAUSS | full | "Daymet weather variables include daily day length". daymet README |
| CODATA | full | `dcat:temporalResolution` in the CDIF handbook. DDI-CDI `ScopedMeasure.frequency` is a partial match |
| OMOP / GAIA | partial | Every value has its own time window (`attr_start_date`, `attr_end_date`). Missing: the grain is not named |
| CHEL | not recorded | No time grain is stated. Closest: each release is tied to a set of source data vintages |

A partial match says what is missing. A not-supported entry names the closest thing the source has.

The C-HER and amadeus rows in `envar_temporal.evidence.yaml`:

```yaml
temporal_resolution:
  supported_by:
  - source: cher
    support:
    - type: documentation
      document: cher-metadata-overview
      locator: §2.2.1, p. 8
      snippet: Temporal resolution is the frequency or granularity
      match: full
      explanation: Temporal resolution is a coded field of every resource (A00 annual, M00 monthly,
        W00 weekly).
      status: verified
  - source: amadeus
    support:
    - type: documentation
      document: amadeus-gridmet-vignette
      locator: Available inputs and data availability
      snippet: 'Temporal resolution: daily; each download is an annual NetCDF file for one variable.'
      match: full
      explanation: The vignette of each dataset gives its temporal resolution; gridMET is daily.
      status: verified
```

`document` is an id in `sources.yaml`, where each document has a URL fixed to a version.

## When a source does not have it

`months_covered` lists the months a value was computed from. C-HER and amadeus do not record that.

| Source | Verdict | Why, and the closest thing |
|---|---|---|
| C-HER | `not_recorded` | The temporal extent is one start date and one end date, and the resolution codes have no season. Closest: the temporal extent |
| amadeus | `not_recorded` | The `date` argument takes one date or one start and one end date. Closest: `process_gridmet.date` |

A not-supported entry is written only where the source should have the information. Out of scope is not recorded.

## How an item gets `status: verified`

1. A person writes the item: source, document, place in the document, and the quote or field name.
2. `just check-evidence` downloads the document from the URL in the registry.
3. It looks for the quote (`documentation`, `argument`), the field name (`schema`) or the column and value (`output`).
4. It writes a line to `evidence.lock.yaml`: a hash of the item and the sha256 of the document.
5. `just test` accepts `verified` only with that line. An edited quote or a changed document fails the test until the check is run again. CI runs this offline part.

## Vocabulary

| Type | Means |
|---|---|
| `schema` | the source has a field for it |
| `documentation` | the source's documentation states it |
| `output` | a real output file of the source contains it |
| `argument` | a paper argues the information is needed |

| Status | Means |
|---|---|
| `verified` | passed the check against a public document |
| `confirmed` | a named person (ORCID, date, basis) vouches for it from a source that is not public |
| `unverified` | everything else, including every not-supported entry |

Reasons of a not-supported entry: `not_recorded`, `implicit`, `different_granularity`, `different_concept`, `not_sure`.

## Numbers on 2026-12-10

127 slots have an evidence entry, with 583 support items (all verified) and 275 not-supported entries. 126 documents are registered. 5 slots have a `no_support_found` entry and 52 slots are in `unreviewed.yaml`.

| Source | Full | Partial | Not supported |
|---|---|---|---|
| C-HER | 12 | 65 | 49 |
| amadeus | 12 | 49 | 59 |
| DeGAUSS | 24 | 43 | 37 |
| OMOP / GAIA | 32 | 35 | 46 |
| CHEL | 13 | 39 | 56 |
| CODATA | 27 | 68 | 28 |

Counted in slots. A slot is full for a source when at least one of its items is a full match.

## What the check does not prove

- The quote or field is in the document. Whether it is read correctly is a person's judgement (`match`, `explanation`).
- Not-supported entries cannot be checked by a script and stay `unverified`. Only their closest-thing item is checked.
- A quote with `...` proves less than a continuous one: the parts may match in any order.
- Only public documents count. The C-HER database schema and code are internal and were not read. `amadeus_schema` is not included.
- The slots in `unreviewed.yaml` were not checked against any source. The list can only shrink.
