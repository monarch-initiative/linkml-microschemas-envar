# Target geography types: points, grids, states and other polygons

Explainer for [#131](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/131), which adds grids, states, lines and polygons to `target_geography_type`, a cell size for grid targets, and renames `point_residence` to `point` ([#45](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/45)). The H3 resolution of hexagon targets was added in [#132](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/132) for [#51](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/51).

`target_geography_type` says what the values of a file are attached to. Until now it had a point at the residence, four census units, H3 hexagons and water system areas. A table on a 30 m grid, a 1/24 degree grid, a set of urban-area polygons or one value per state had no value. This change adds four values (`line`, `polygon`, `regular_grid`, `state`) and two slots for the cell size of a grid, and renames `point_residence` to `point`.

## The values

| Value | What the values sit on | Size slot |
|---|---|---|
| `point` | one location by its coordinates: a residence, a work place, a station, a facility | none |
| `line` | line features such as road segments | none |
| `polygon` | polygons of a set with no value of its own: urban areas, study areas, buffers, intersections | none |
| `regular_grid` | cells of an evenly spaced grid, in metres, degrees or arc-seconds | `target_grid_cell_size_m`, required |
| `state` | US states and state equivalents | none |
| `census_block_group`, `census_tract`, `zcta`, `county` | census units, unchanged | `target_geography_vintage`, required |
| `h3_hex` | H3 hexagons, unchanged | `target_h3_resolution`, required |
| `public_water_system` | water system service areas, unchanged | none |

## One grid value with a size

There is one `regular_grid` value, not one per grid family (`grid_1km`, `grid_0_25deg`, `raster_30arcsec`, ...). The grid families differ only in their cell size and the unit it is defined in, and a value per size would never be complete. The size is a number:

```yaml
spatial_reference:
  native_geometry:
    geometry_kind: RegularGrid
    native_spatial_resolution_m: 30
  extraction_method: not_extracted
  target_geography_type: regular_grid
  target_grid_cell_size_m: 30
  target_grid_cell_size_descriptor: "30 m x 30 m"
```

`target_grid_cell_size_m` follows the rule of `native_spatial_resolution_m` (decided in [#113](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/113) for [#106](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/106)): one number per grid, the larger side for unequal sides, and for a grid in degrees the nominal size the producer states in metres. Where the producer states none, the larger side converted at the equator, where one degree is about 111 km. The exact size in the unit of the grid goes in the optional `target_grid_cell_size_descriptor`.

| Grid | `target_grid_cell_size_m` | `target_grid_cell_size_descriptor` |
|---|---|---|
| C-HER `m30` | 30 | 30 m x 30 m |
| gridMET | 4000 (the producer's "4 km") | 1/24 degree |
| VIIRS VNP46A4 nighttime lights | 463 (15/3600 degree x 111 km) | 15 arc-second |

Why a number in metres and not the degrees: the gaiaCatalog record of VIIRS VNP46A4 writes `dcat:spatialResolutionInMeters: 0.00416666666666666`, which is the 15 arc-second cell in degrees, in a field for metres. A reader who takes the field at its word gets a 4 mm grid. The rule says which number to write.

The size is required by a class rule when `target_geography_type` is `regular_grid`, and only then. When the values are delivered on the source grid, it is the same number as `native_spatial_resolution_m`.

## H3 hexagons with a resolution

Explainer for [#132](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/132), which adds `target_h3_resolution` ([#51](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/51)).

`h3_hex` alone covers 16 cell sizes: a CHEL Hex3 cell is about 12,000 km2, a C-HER resolution 8 cell 0.74 km2. The resolution is an integer from 0 to 15, required by a class rule when `target_geography_type` is `h3_hex`:

```yaml
spatial_reference:
  target_geography_type: h3_hex
  target_h3_resolution: 8
```

Edge length and area are not stored. They follow from the resolution through [H3's own tables](https://h3geo.org/docs/core-library/restable/), and a size written next to the resolution could disagree with it. When the values are delivered on the source's H3 grid, the number is the same as `h3_resolution` of `native_geometry`.

## `point` instead of `point_residence`

`point_residence` said two things: the value sits on a point, and the point is the patient's home. The second is now said by `location_model` and `place_role` ([#130](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/130)). A table of stations or facilities before linkage, and a value at a work place, are points too.

```yaml
spatial_reference:
  target_geography_type: point
linkage_method:
  location_model: fixed_places
  places:
    - place_role: work
```

This is a breaking change: a record with `point_residence` no longer validates. Write `point`. All records, examples, tests, slides and explainers in this repository are converted.

## Vector data with no resolution

`point`, `line` and `polygon` have no size slot, because their features have no cell size. A road table with one value per segment:

```yaml
spatial_reference:
  native_geometry:
    geometry_kind: VectorLine
  extraction_method: not_extracted
  target_geography_type: line
```

The source side of the same problem, `native_spatial_resolution_m` being required for vector data, was fixed in [#52](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/52) for [#42](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/42): the slot exists only on `RegularGrid`.

## What is not enforced

These validate and nothing blocks:

- a cell size with a target type other than `regular_grid`, or an H3 resolution with a target type other than `h3_hex`;
- a `target_h3_resolution` that differs from `h3_resolution` of an `H3Grid` source while `extraction_method` is `not_extracted`;
- a cell size that differs from `native_spatial_resolution_m` while `extraction_method` is `not_extracted`;
- a degree size in `target_grid_cell_size_m`, as in the VIIRS record above. A rule cannot tell 0.004 m from 0.004 degree;
- `regular_grid` with no CRS, origin or cell alignment of the target grid. `crs` is the coordinate system of the source;
- `polygon` with nothing that names the polygon set. `target_geography_vintage` is required for census units only;
- `state` with no `target_geography_vintage`. State boundaries are not redrawn with each census, so the census rule does not include it.

## What the reference sources have

| Slot or value | Support |
|---|---|
| `point` | full in C-HER (resolution code `pnt`, "Point locations") and DeGAUSS (each value at the coordinates of one input row); partial in gaiaDB, gaiaCatalog (`GeometryEnum`), amadeus (point or polygon locations) and CDIF (coordinate-based points) |
| `line` | partial in C-HER (roads stored as vector data, in the arXiv paper), gaiaCatalog (`linestring`) and CDIF (lines) |
| `polygon` | partial in gaiaCatalog (urban areas as `multipolygon`), amadeus (polygons passed in), CHEL (population on ZIP3 x Hex3 slivers, a privacy step) and CDIF (polygons) |
| `regular_grid` | full in C-HER (`m30`, a 30 m x 30 m grid); partial in gaiaCatalog (a raster dataset) and CDIF (values on a regular grid) |
| `state` | full in C-HER (`s00`, "State-level data"); partial in CHEL (state polygons as a reference layer, no values on them) and CDIF (states as an administrative unit) |
| `target_grid_cell_size_m` | full in C-HER (`m30`), gaiaCatalog (`dcat:spatialResolutionInMeters: 30.0` on the land surface temperature raster) and CDIF (`dcat:spatialResolutionInMeters`) |
| `target_grid_cell_size_descriptor` | full in C-HER ("30 m × 30 m grid"); partial in gaiaCatalog ("15 arc second" in a description) and CDIF (cell spacing in a grid definition) |
| `target_h3_resolution` | full in C-HER (all exposure data converted to H3 resolution 8, code `h08`) and CHEL (Hex3); partial in amadeus (H3 resolution 8 hexagons in the NARR vignette); not recorded in CDIF, which names discrete global grids but no property for their resolution |

CHEL, DeGAUSS and amadeus have no grid targets, so the two size slots are out of their scope: CHEL attaches values to H3 cells, DeGAUSS and amadeus to the points or polygons passed in. DeGAUSS and the gaiaCatalog have no H3 targets, so `target_h3_resolution` is out of their scope.

The gaiaCatalog records also change the verdict on the source side: `native_spatial_resolution_m` and `native_spatial_resolution_descriptor` had "not recorded" for OMOP GIS, written before the gaiaCatalog was read. They now have partial support from the same two records.
