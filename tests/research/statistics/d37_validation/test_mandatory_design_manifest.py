from __future__ import annotations

from collections import Counter

from src.research.statistics.d37_validation.mandatory_design_manifest import (
    HOLM_THRESHOLD_COUNT,
    MANDATORY_CELL_COUNT,
    MANDATORY_DESIGNS,
    MINIMUM_REPLICATIONS_PER_DESIGN,
    SENTINEL_DESIGN_IDS,
    SIMULTANEOUS_CONFIDENCE_LEVEL,
    compute_design_identity,
)


def test_manifest_has_exact_frozen_cardinality() -> None:
    assert len(MANDATORY_DESIGNS) == 1916
    assert HOLM_THRESHOLD_COUNT == 374
    assert MANDATORY_CELL_COUNT == 716584
    assert SIMULTANEOUS_CONFIDENCE_LEVEL == 0.9999999860449019
    assert MINIMUM_REPLICATIONS_PER_DESIGN == 74800000


def test_manifest_design_and_identity_are_unique() -> None:
    assert len(
        {design.design_id for design in MANDATORY_DESIGNS}
    ) == len(MANDATORY_DESIGNS)
    assert len(
        {design.design_identity for design in MANDATORY_DESIGNS}
    ) == len(MANDATORY_DESIGNS)


def test_manifest_has_no_duplicate_scientific_design() -> None:
    scientific_facts = [
        design.scientific_facts()
        for design in MANDATORY_DESIGNS
    ]

    assert len(set(scientific_facts)) == len(scientific_facts)


def test_every_manifest_row_is_mandatory() -> None:
    assert {
        design.mandatory_status
        for design in MANDATORY_DESIGNS
    } == {"MANDATORY"}


def test_manifest_represents_all_frozen_families_and_counts() -> None:
    assert {
        design.dgp_family
        for design in MANDATORY_DESIGNS
    } == {
        f"N{index}"
        for index in range(1, 15)
    }
    assert {
        design.support_family
        for design in MANDATORY_DESIGNS
    } == {
        f"S{index}"
        for index in range(1, 10)
    }
    assert {
        design.supported_month_count
        for design in MANDATORY_DESIGNS
    } == set(range(24, 37))


def test_s1_and_s9_have_only_their_frozen_counts() -> None:
    assert {
        design.supported_month_count
        for design in MANDATORY_DESIGNS
        if design.support_family == "S1"
    } == {36}
    assert {
        design.supported_month_count
        for design in MANDATORY_DESIGNS
        if design.support_family == "S9"
    } == {24}


def test_latent_support_dgp_uses_only_specific_support_pairing() -> None:
    n10_designs = [
        design
        for design in MANDATORY_DESIGNS
        if design.dgp_family == "N10"
    ]

    assert len(n10_designs) == 12
    assert {
        design.support_family
        for design in n10_designs
    } == {"S6"}
    assert {
        design.supported_month_count
        for design in n10_designs
    } == set(range(24, 36))


def test_ar_rho_grid_is_applied_only_to_compatible_dgps() -> None:
    rho_by_family: dict[str, set[float]] = {}
    illegal_families: set[str] = set()

    for design in MANDATORY_DESIGNS:
        parameters = dict(design.dependence_parameters)
        if "rho" not in parameters:
            continue
        rho_by_family.setdefault(
            design.dgp_family,
            set(),
        ).add(float(parameters["rho"]))
        if design.dgp_family not in {"N4", "N5"}:
            illegal_families.add(design.dgp_family)

    assert illegal_families == set()
    assert rho_by_family == {
        "N4": {0.25, 0.5, 0.7},
        "N5": {-0.5, -0.25},
    }


def test_manifest_uses_stable_canonical_order() -> None:
    assert [
        design.design_id
        for design in MANDATORY_DESIGNS
    ] == sorted(
        design.design_id
        for design in MANDATORY_DESIGNS
    )


def test_design_identity_replays_from_scientific_facts() -> None:
    assert all(
        design.design_identity
        == compute_design_identity(design)
        for design in MANDATORY_DESIGNS
    )


def test_support_layout_cardinality_matches_compatibility_contract() -> None:
    non_n10 = [
        design
        for design in MANDATORY_DESIGNS
        if design.dgp_family != "N10"
    ]
    dgp_variants = {
        (design.dgp_family, design.dgp_parameter_set)
        for design in non_n10
    }
    counts = Counter(
        (design.dgp_family, design.dgp_parameter_set)
        for design in non_n10
    )

    assert len(dgp_variants) == 17
    assert set(counts.values()) == {112}


def test_sentinel_inventory_is_frozen_and_manifest_backed() -> None:
    manifest_ids = {
        design.design_id
        for design in MANDATORY_DESIGNS
    }

    assert len(SENTINEL_DESIGN_IDS) == 10
    assert len(set(SENTINEL_DESIGN_IDS)) == 10
    assert set(SENTINEL_DESIGN_IDS) <= manifest_ids
