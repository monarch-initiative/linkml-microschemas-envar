# Basis of spatial detail

Issue [#64](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/64), PR [#103](https://github.com/monarch-initiative/linkml-microschemas-envar/pull/103).

Explainer for [#103](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/103), which adds `exposure_model_spatial_detail_basis` (optional, on `ExposureModel`).

A map with small tiles is not always a detailed map. The cell size says how fine the grid is. The new slot says where the differences between neighbouring cells come from, so whether the values hold information at that scale.

Example: a park and a car park in two neighbouring cells in Phoenix, same elevation, on a July afternoon. What each product can tell apart:

| Product | Cell size | Value of the slot | Park vs car park |
|---|---|---|---|
| MODIS land surface temperature | 1 km | `cell_observation` | Each pixel is observed, the two cells differ |
| WRF with an urban canopy scheme | set per run | `urban_form` | The model knows buildings and streets |
| PM2.5 model with land-use predictors | 1 km | `land_cover` | The model knows vegetation and imperviousness of each cell |
| HRRR | 3 km | `land_cover` | Same kind of information, but one cell covers both |
| PRISM, Daymet, gridMET | 800 m to 4 km | `terrain` | Stations plus elevation. Same elevation, nearly the same value |
| CHEL (tract values on H3 resolution 3) | about 12,000 km² | `finer_data_aggregated` | The difference was in the input and is averaged out |
| C-HER county radon zone on H3 resolution 8 | under 1 km² | `coarser_data_only` | Every hexagon of the county has the county value |

```yaml
exposure_model:
  exposure_model_type: spatial_interpolation
  exposure_model_spatial_detail_basis: terrain
```

## How to pick a value
For a modelled product, name the most detailed kind of information about the cell that the model uses, in the order `urban_form`, `land_cover`, `terrain`, `coarser_data_only`. For a blend, the component that gives the spatial pattern counts. It is read from the product documentation and is the same for every record of a product. Leave it out for station data.

## Why not a yes/no slot (option 1 of this issue)
The land model of HRRR accounts for land use, so a yes/no slot would say yes for HRRR. Gause et al. 2026 name HRRR as a product that misses differences between neighbourhoods. The slot has to be read together with the cell size: `land_cover` at 3 km and `land_cover` at 100 m are different things.

## Not done
Option 2 (a within-cell dispersion value) is a value per cell and time and needs a column in `DataLayout`, close to [#40](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/40). Option 3 (a fitness-for-use flag) belongs to [#19](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/19).

## The design is quite uncertain
1. The line between `urban_form` and `land_cover` is hard to draw for statistical models.
2. HRRR, ERA5 and a 1 km land-use regression all get `land_cover`. Only the cell size tells them apart.
3. Four values (`cell_observation`, `finer_data_aggregated`, `land_surface`, `no_land_surface`) would be easier to curate and may be enough.
4. No record uses the slot yet.
5. Four values describe the model of the source product, two (`finer_data_aggregated`, `coarser_data_only`) describe what a repository did when it put values on its own cells. That is two pipeline stages in one slot ([#107](https://github.com/monarch-initiative/linkml-microschemas-envar/issues/107)).
6. Nothing ties it to `exposure_model_type`: `direct_measurement` with `terrain` validates.
7. The evidence from the six reference sources (CHEL, C-HER, GAIA: partial) is all for the two regridding values. The four model values rest on Gause et al. 2026 and the product documentation.
