"""Tests for the metadata-completeness checker.

The six gradient files are the contract: each tier-branded sidecar must score
the way its brand promises (core files Core-clean, readiness strictly climbing
core → recommended → ideal), and the counter-examples must come out BLOCKED
with exactly their deliberately-dropped Core fields.
"""

from pathlib import Path

import pytest
import yaml
from linkml_microschemas_envar.checker import (
    CompletenessChecker,
    format_report,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
VALID_DIR = REPO_ROOT / "tests" / "data" / "valid"
INVALID_DIR = REPO_ROOT / "tests" / "data" / "invalid"


@pytest.fixture(scope="module")
def checker() -> CompletenessChecker:
    return CompletenessChecker()


def gradient(checker: CompletenessChecker, variable: str) -> dict:
    return {
        tier: checker.check_file(VALID_DIR / f"EnvironmentalExposureRecord-{variable}_{tier}.yaml")
        for tier in ("core", "recommended", "ideal")
    }


@pytest.mark.parametrize("variable", ["tmax", "pm25"])
def test_gradient_is_monotonic_and_core_clean(checker, variable):
    reports = gradient(checker, variable)
    for tier, report in reports.items():
        assert report.valid, f"{variable}_{tier} must validate"
        assert not report.blocking, f"{variable}_{tier} must not be BLOCKED: {report.blocking}"
        got, of = report.scores["core"]
        assert got == of, f"{variable}_{tier} must be Core-clean ({got}/{of})"
    assert (
        reports["core"].readiness < reports["recommended"].readiness < reports["ideal"].readiness
    ), f"{variable} readiness must climb core → recommended → ideal"


@pytest.mark.parametrize("variable", ["tmax", "pm25"])
def test_counter_examples_are_blocked(checker, variable):
    report = checker.check_file(
        INVALID_DIR / f"EnvironmentalExposureRecord-{variable}_core_missing.yaml"
    )
    assert report.valid is False, "counter-examples must fail validation"
    assert report.blocked
    # the deliberately-dropped required fields must surface as blocking
    assert "day_boundary_convention" in report.blocking


def test_conditionally_core_context_switches(checker):
    """A long-format layout makes variable_column/variable_key Core; wide does not."""
    base = {
        "data_layout": {"table_orientation": "wide", "value_column": "tmax"},
    }
    report = checker.check(base)
    assert "variable_column" not in report.blocking
    long_layout = {
        "data_layout": {"table_orientation": "long", "value_column": "value"},
    }
    report = checker.check(long_layout)
    assert "variable_column" in report.blocking
    assert "variable_key" in report.blocking


def test_lagged_analysis_requires_clinical_date_convention(checker):
    """SPEC rule 8: lag_alignment_applied != none makes the clinical-side
    day convention Core; an unlagged analysis leaves it Optional."""
    lagged = {"linkage_method": {"lag_alignment_applied": "lag_n_days"}}
    assert "clinical_date_assignment_convention" in checker.check(lagged).blocking
    unlagged = {"linkage_method": {"lag_alignment_applied": "none"}}
    assert "clinical_date_assignment_convention" not in checker.check(unlagged).blocking


def test_linkage_strategy_switches_its_parameters(checker):
    station = {"linkage_method": {"linkage_strategy": "nearest_station_with_max_distance"}}
    report = checker.check(station)
    assert "linkage_max_distance_to_station_m" in report.blocking
    assert "linkage_buffer_radius_m" not in report.blocking
    buffer = {"linkage_method": {"linkage_strategy": "buffer_aggregation_around_location"}}
    report = checker.check(buffer)
    assert "linkage_buffer_radius_m" in report.blocking
    assert "linkage_buffer_aggregation_method" in report.blocking
    # the residence buffer is not the product's extraction buffer (#69)
    assert "extraction_buffer_m" not in report.blocking


def test_location_model_switches_the_place_list(checker):
    """A place list and the basis of its hours are Core for fixed_places only (#9)."""
    fixed = checker.check({"linkage_method": {"location_model": "fixed_places"}})
    assert {"places", "place_role", "time_at_place_basis"} <= set(fixed.blocking)
    for model in ("residence_only", "person_anchored"):
        report = checker.check({"linkage_method": {"location_model": model}})
        assert not {"places", "time_at_place_basis", "location_model"} & set(report.blocking)
        assert "place_role" not in [s.name for s in report.slots]
    assert "location_model" in checker.check({"linkage_method": {"lag_alignment_applied": "none"}}).blocking
    # an address slot given per place counts, as it does on the linkage block
    places = [{"place_role": "work", "address_source": "survey"}]
    linkage = {"location_model": "fixed_places", "time_at_place_basis": "self_reported", "places": places}
    report = checker.check({"linkage_method": linkage})
    assert not {"places", "place_role", "time_at_place_basis"} & set(report.blocking)
    assert {s.name: s.present for s in report.slots}["address_source"]


def _with_geometry(**geometry) -> dict:
    return {"spatial_reference": {"native_geometry": geometry}}


def test_geometry_kind_selects_the_scored_slots(checker):
    """Only the slots of the declared geometry count (issue #42)."""
    grid = checker.check(_with_geometry(geometry_kind="RegularGrid"))
    assert "native_spatial_resolution_m" in grid.blocking
    assert "h3_resolution" not in [s.name for s in grid.slots]
    hexagons = checker.check(_with_geometry(geometry_kind="H3Grid"))
    assert "h3_resolution" in hexagons.blocking
    assert "native_spatial_resolution_m" not in [s.name for s in hexagons.slots]
    polygons = checker.check(_with_geometry(geometry_kind="VectorPolygon"))
    assert not {"native_spatial_resolution_m", "h3_resolution"} & {s.name for s in polygons.slots}


@pytest.mark.parametrize("geometry_kind", ["Banana", "Geometry", "SourceDataset", ["RegularGrid"]])
def test_unusable_geometry_kind_scores_the_shared_slots_only(checker, geometry_kind):
    """Validation reports the bad value; scoring must not crash or guess."""
    report = checker.check(_with_geometry(geometry_kind=geometry_kind))
    assert report.valid is False
    names = {s.name for s in report.slots}
    assert "geometry_kind" in names
    assert not {"native_spatial_resolution_m", "h3_resolution"} & names


def test_native_geometry_is_core(checker):
    """Leaving the geometry out must not be a way around its Core slots."""
    blocking = checker.check({"spatial_reference": {}}).blocking
    assert "native_geometry" in blocking
    assert "geometry_kind" in blocking


def test_slot_universe_without_instance_covers_every_geometry(checker):
    """The tier invariants in test_schema.py iterate this: subclasses included."""
    owners = {name: owner for name, _tier, _module, owner in checker.slot_universe()}
    assert owners["native_spatial_resolution_m"] == "RegularGrid"
    assert owners["h3_resolution"] == "H3Grid"


def test_population_weighting_context_is_cross_module(checker):
    """Either half of the two-class disjunction puts the slot in context."""
    spatial_half = {"spatial_reference": {"extraction_method": "population_weighted_mean"}}
    assert "population_weighting_source" in checker.check(spatial_half).blocking
    linkage_half = {"linkage_method": {"linkage_strategy": "population_weighted_area_to_location"}}
    assert "population_weighting_source" in checker.check(linkage_half).blocking
    neither = {"spatial_reference": {"extraction_method": "nearest_cell"}}
    assert "population_weighting_source" not in checker.check(neither).blocking


@pytest.mark.parametrize("unit", ["census_block_group", "census_tract", "zcta", "county"])
def test_census_target_geography_requires_its_vintage(checker, unit):
    """A census unit needs its boundary vintage; a point or a hexagon does not (#46)."""
    census = {"spatial_reference": {"target_geography_type": unit}}
    assert "target_geography_vintage" in checker.check(census).blocking
    census["spatial_reference"]["target_geography_vintage"] = "2020"
    assert "target_geography_vintage" not in checker.check(census).blocking
    for other in ("point", "h3_hex", "state", "regular_grid", "polygon"):
        report = checker.check({"spatial_reference": {"target_geography_type": other}})
        assert "target_geography_vintage" not in report.blocking


def _spatial(checker, **slots):
    """Validation messages and blocking slots of tmax_core with the given spatial slots set."""
    record = yaml.safe_load((VALID_DIR / "EnvironmentalExposureRecord-tmax_core.yaml").read_text())
    record["spatial_reference"] |= slots
    report = checker.check(record)
    return report.validation_messages, report.blocking


def test_regular_grid_target_requires_its_cell_size(checker):
    """A grid target needs its cell size in metres (#45); the other target types do not."""
    messages, blocking = _spatial(checker, target_geography_type="regular_grid")
    assert "target_grid_cell_size_m" in blocking
    assert any("'target_grid_cell_size_m' is a required property" in m for m in messages)
    assert _spatial(checker, target_geography_type="regular_grid", target_grid_cell_size_m=1000) == ([], [])
    for other in ("point", "line", "polygon", "state"):
        assert _spatial(checker, target_geography_type=other) == ([], [])


def test_h3_target_requires_its_resolution(checker):
    """A hexagon target needs its H3 resolution, 0 to 15 (#51); the other target types do not."""
    assert _spatial(checker, target_geography_type="h3_hex", target_h3_resolution=8) == ([], [])
    messages, blocking = _spatial(checker, target_geography_type="h3_hex")
    assert "target_h3_resolution" in blocking
    assert any("'target_h3_resolution' is a required property" in m for m in messages)
    for out_of_range in (-1, 16):
        messages, _ = _spatial(checker, target_geography_type="h3_hex", target_h3_resolution=out_of_range)
        assert any(str(out_of_range) in m for m in messages)
    for other in ("point", "regular_grid", "census_tract"):
        _, blocking = _spatial(checker, target_geography_type=other)
        assert "target_h3_resolution" not in blocking


@pytest.mark.parametrize(
    ("size_slot", "value", "target"),
    [("target_h3_resolution", 8, "h3_hex"), ("target_grid_cell_size_m", 1000, "regular_grid")],
)
def test_size_slot_only_with_its_target_type(checker, size_slot, value, target):
    """A resolution or cell size given means its target type (#51): a point with either fails."""
    messages, _ = _spatial(checker, target_geography_type="point", **{size_slot: value})
    assert any(target in m for m in messages), messages


def test_point_replaces_point_residence(checker):
    """`point_residence` became `point` (#45): the role of the place is in location_model and place_role."""
    assert _spatial(checker, target_geography_type="point") == ([], [])
    messages, _ = _spatial(checker, target_geography_type="point_residence")
    assert any("point_residence" in m for m in messages)


def test_declared_native_units_require_conversion_formula(checker):
    """Declaring native units (value_presence rule) makes the conversion
    formula Core; products with no conversion stay untouched."""
    declared = {"variable_identity": {"native_units_ucum": "K"}}
    assert "unit_conversion_formula" in checker.check(declared).blocking
    undeclared = {"variable_identity": {"units_ucum": "Cel"}}
    assert "unit_conversion_formula" not in checker.check(undeclared).blocking


def test_vertical_level_requires_its_type(checker):
    """A level makes its type Core (#76); without a level the type is not asked for."""
    report = checker.check({"spatial_reference": {"vertical_level": 850}})
    assert "vertical_level_type" in report.blocking
    assert any("'vertical_level_type' is a required property" in m for m in report.validation_messages)
    typed = checker.check({"spatial_reference": {"vertical_level": 850, "vertical_level_type": "pressure"}})
    assert not any("vertical_level" in m for m in typed.validation_messages)
    assert "vertical_level_type" not in checker.check({"spatial_reference": {}}).blocking


def test_vertical_level_column_requires_the_level_type(checker):
    """A level column in data_layout makes the type Core across classes (#105)."""
    column = {"data_layout": {"vertical_level_column": "level"}}
    report = checker.check(column)
    assert "vertical_level_type" in report.blocking
    assert not any("vertical_level_column" in m for m in report.validation_messages)
    typed = {**column, "spatial_reference": {"vertical_level_type": "pressure"}}
    assert "vertical_level_type" not in checker.check(typed).blocking


def test_cf_cell_methods_core_only_for_cf_products(checker):
    """A CF:-prefixed standard_name makes cf_cell_methods Core; ENVAR does not."""
    cf_product = {"variable_identity": {"standard_name": "CF:air_temperature"}}
    report = checker.check(cf_product)
    assert "cf_cell_methods" in report.blocking
    non_cf_product = {"variable_identity": {"standard_name": "ENVAR:heat_index"}}
    report = checker.check(non_cf_product)
    assert "cf_cell_methods" not in report.blocking


def test_missing_reason_explains_recommended_but_not_core(checker):
    instance = {
        # recommended slot absent + reason -> explained (counts as present)
        "variable_identity": {"target_concept_id_missing_reason": "not_provided_by_source"},
        # core slot absent + reason -> still blocking
        "temporal_reference": {"day_boundary_convention_missing_reason": "under_investigation"},
    }
    report = checker.check(instance)
    assert "target_concept_id" in report.explained_null
    assert "target_concept_id" not in report.missing["recommended"]
    assert "day_boundary_convention" in report.blocking


@pytest.mark.parametrize(
    "convention",
    ["starting_0600_gmt", "starting_0700_gmt", "starting_0900_gmt", "ending_0900_gmt"]
    + ["starting_0900_local", "ending_0900_local", "local_standard_midnight"],
)
def test_day_boundary_accepts_fixed_hour_days(checker, convention):
    """A day cut at a fixed hour is declared together with the date it is filed under."""
    record = yaml.safe_load((VALID_DIR / "EnvironmentalExposureRecord-tmax_core.yaml").read_text())
    record["temporal_reference"]["day_boundary_convention"] = convention
    report = checker.check(record)
    assert report.valid, report.validation_messages


NIGHT = {"diurnal_partition": "night", "diurnal_partition_basis": "unknown"}


def _temporal(checker, **slots):
    """Validation messages and blocking slots of tmax_core with the given temporal slots set."""
    record = yaml.safe_load((VALID_DIR / "EnvironmentalExposureRecord-tmax_core.yaml").read_text())
    record["temporal_reference"] |= slots
    report = checker.check(record)
    return report.validation_messages, report.blocking


@pytest.mark.parametrize("resolution", ["six_hourly", "sixteen_day", "monthly", "irregular", "not_applicable"])
def test_part_of_the_day_combines_with_any_grain(checker, resolution):
    """The part of the day is a slot next to the grain (#44): each new grain validates with and without it."""
    assert _temporal(checker, temporal_resolution=resolution)[0] == []
    if resolution != "not_applicable":
        assert _temporal(checker, temporal_resolution=resolution, **NIGHT)[0] == []


def test_sub_hourly_needs_its_step(checker):
    """`sub_hourly` is one value for every step below an hour, so the window in seconds is required."""
    messages, _ = _temporal(checker, temporal_resolution="sub_hourly")
    assert any("'temporal_aggregation_window_seconds' is a required property" in m for m in messages)
    assert _temporal(checker, temporal_resolution="sub_hourly", temporal_aggregation_window_seconds=120)[0] == []


def test_diurnal_partition_requires_its_basis(checker):
    """A day, evening or night value makes the basis Core (#44); `unknown` is an answer."""
    messages, blocking = _temporal(checker, diurnal_partition="night")
    assert "diurnal_partition_basis" in blocking
    assert any("'diurnal_partition_basis' is a required property" in m for m in messages)
    assert _temporal(checker, **NIGHT) == ([], [])
    assert "diurnal_partition_basis" not in _temporal(checker)[1]
    messages, _ = _temporal(checker, diurnal_partition_basis="unknown")
    assert any("'diurnal_partition' is a required property" in m for m in messages)


def test_fixed_local_hours_need_the_hours(checker):
    """Fixed clock hours make the hours Core; a satellite observation may give one local time."""
    fixed = {"diurnal_partition": "night", "diurnal_partition_basis": "fixed_local_hours"}
    messages, blocking = _temporal(checker, **fixed)
    assert "diurnal_partition_hours" in blocking
    assert any("'diurnal_partition_hours' is a required property" in m for m in messages)
    assert _temporal(checker, **fixed, diurnal_partition_hours="23:00-07:00") == ([], [])
    assert _temporal(checker, **fixed, diurnal_partition_hours="23:00")[0], "one time is not a range"
    overpass = {"diurnal_partition": "night", "diurnal_partition_basis": "satellite_overpass"}
    assert _temporal(checker, **overpass) == ([], [])
    assert _temporal(checker, **overpass, diurnal_partition_hours="22:30") == ([], [])


@pytest.mark.parametrize("basis", [{}, {"diurnal_partition_basis": "sunrise_sunset"}, {"diurnal_partition_basis": "unknown"}])
def test_clock_hours_only_with_fixed_hours_or_an_overpass(checker, basis):
    """Hours with no basis, or with a basis whose hours change with date and place, are rejected."""
    assert _temporal(checker, diurnal_partition="night", diurnal_partition_hours="23:00-07:00", **basis)[0]


@pytest.mark.parametrize("hours", ["11pm-7am", "24:00-07:00", "7:00"])
def test_diurnal_partition_hours_are_24_hour_clock_times(checker, hours):
    messages, _ = _temporal(checker, **NIGHT, diurnal_partition_hours=hours)
    assert any(hours in m for m in messages)



def test_tool_run_accepts_several_located_inputs(checker):
    """Locator, hash and row count are given per input file, not once per run."""
    path = VALID_DIR / "EnvironmentalExposureRecord-tmax_core.yaml"
    record = yaml.safe_load(path.read_text())
    record["tool_run"]["input_files"] = [
        {"input_file_locator": "inputs/addresses.csv", "input_file_sha256": "9f8e7d...", "input_row_count": 3},
        {"input_file_locator": "https://example.org/grid.nc"},
    ]
    report = checker.check(record)
    assert report.valid, report.validation_messages
    present = {s.name for s in report.slots if s.present}
    assert {"input_files", "input_file_locator", "input_file_sha256", "input_row_count"} <= present
    for slot, value in (("input_file_sha256", "9f8e7d..."), ("input_row_count", 3)):
        record["tool_run"] = {"tool_name": "daymet", "tool_version": "1.0.0", slot: value}
        assert not checker.check(record).valid, f"{slot} is no longer a slot of the run"


def test_heat_metric_module_only_counts_when_present(checker):
    without = checker.check({})
    assert "heat_metric_family" not in [s.name for s in without.slots]
    with_metric = checker.check({"derived_heat_metric": {"heat_metric_family": "heat_index"}})
    names = {s.name: s for s in with_metric.slots}
    assert "heat_metric_family" in names
    # equation slots switch to Core for the equation-based families
    assert names["equation_variant"].effective_tier == "core"


@pytest.mark.parametrize("family", ["tmax", "tmin", "tmean", "land_surface_temperature"])
def test_equation_slots_are_core_only_for_equation_families(checker, family):
    """A metric that is not computed from an equation leaves the equation slots empty (#91)."""
    record = yaml.safe_load((VALID_DIR / "EnvironmentalExposureRecord-tmax_core.yaml").read_text())
    equation_slots = {"equation_variant", "equation_inputs", "equation_validity_range"}
    record["derived_heat_metric"] = {
        "heat_metric_family": family,
        "indoor_outdoor": "outdoor",
        "equation_variant_missing_reason": "not_applicable",
    }
    report = checker.check(record)
    assert report.valid, report.validation_messages
    assert not report.blocking
    assert "equation_variant" in report.explained_null
    # the reason does not stand in for the variant where the rule requires it
    record["derived_heat_metric"]["heat_metric_family"] = "utci"
    report = checker.check(record)
    assert not report.valid
    assert equation_slots <= set(report.blocking)


def test_participant_coverage_is_not_grid_completeness(checker):
    """A complete grid says nothing about how many persons got a value."""
    for block, slot, other in (
        ("uncertainty", "data_completeness_pct", "participant_coverage_pct"),
        ("health_layer_linkage", "participant_coverage_pct", "data_completeness_pct"),
    ):
        present = {s.name: s.present for s in checker.check({block: {slot: 100}}).slots}
        assert present[slot] and not present[other]
    report = checker.check(
        {"health_layer_linkage": {"participant_coverage_pct_missing_reason": "under_investigation"}}
    )
    assert "participant_coverage_pct" in report.explained_null


def test_delivered_resource_version_is_not_the_source_version(checker):
    """The producer's table version never stands in for the source release."""
    for block, slot, other in (
        ("delivered_resource", "resource_version", "source_dataset_version"),
        ("source_dataset", "source_dataset_version", "resource_version"),
    ):
        present = {s.name: s.present for s in checker.check({block: {slot: "002"}}).slots}
        assert present[slot] and not present[other]
    ideal = checker.check_file(VALID_DIR / "EnvironmentalExposureRecord-tmax_ideal.yaml")
    assert {m.name: m.state for m in ideal.modules}["delivered_resource"] == "full"


def test_report_round_trips_to_dict_and_text(checker):
    report = checker.check_file(VALID_DIR / "EnvironmentalExposureRecord-tmax_ideal.yaml")
    data = report.as_dict()
    assert data["scores"]["core"][0] == data["scores"]["core"][1]
    assert data["blocked"] is False
    text = format_report(report)
    assert "Reproducibility-readiness" in text
