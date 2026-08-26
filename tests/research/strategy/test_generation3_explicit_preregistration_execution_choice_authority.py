import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "27-generation-3-explicit-preregistration-execution-choice-authority.json"
)

EXPECTED_FIELDS = {
    "position_sizing_magnitude",
    "timeout_maximum_holding_horizon",
}

EXPECTED_TRACK = "EXPLICIT_G3_PREREGISTRATION_VALUE_RESOLUTION"


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def _records(d: dict) -> dict[str, dict]:
    return {r["execution_field"]: r for r in d["records"]}


def test_explicit_preregistration_execution_choice_authority_exists() -> None:
    assert PATH.exists()


def test_authority_binds_exact_frozen_predecessors() -> None:
    d = _load(PATH)

    assert (
        d["source_resolution_tracks_identity"]
        == "sha256:4ebcb7c9d42dc3df98fe21afbd43b73e02a5f27e9a8df27974239167d032ad51"
    )
    assert (
        d["source_research_integrity_execution_value_freeze_identity"]
        == "sha256:90b73d026778f47d61a24ac2a8b06533df203ce4cda14404c6f6960f7fe2b5b0"
    )
    assert (
        d["source_external_microstructure_cost_authority_identity"]
        == "sha256:46693198c44c960bee798606b4347b6db8fc2e669b43eb023e308af6eb3f8709"
    )


def test_exact_two_explicit_g3_choice_fields_are_governed_once() -> None:
    d = _load(PATH)
    records = _records(d)

    assert set(records) == EXPECTED_FIELDS
    assert len(d["records"]) == 2


def test_both_fields_use_exact_explicit_preregistration_track() -> None:
    d = _load(PATH)

    for record in d["records"]:
        assert record["resolution_track"] == EXPECTED_TRACK
        assert (
            record["authority_class"]
            == "EXPLICIT_NEW_G3_PREREGISTRATION_CHOICE"
        )


def test_choices_must_be_frozen_before_historical_evaluation() -> None:
    d = _load(PATH)

    assert d["choice_must_predate_generation3_evaluation"] is True
    assert d["post_evaluation_choice_allowed"] is False
    assert d["outcome_dependent_selection_allowed"] is False
    assert d["parameter_search_allowed"] is False


def test_position_sizing_requires_one_explicit_result_free_choice() -> None:
    d = _load(PATH)
    r = _records(d)["position_sizing_magnitude"]

    assert r["resolution_status"] == "UNRESOLVED"
    assert r["execution_value"] is None
    assert r["single_value_required"] is True
    assert r["candidate_specific_tuning_allowed"] is False
    assert r["profitability_based_selection_allowed"] is False


def test_timeout_requires_one_explicit_result_free_choice() -> None:
    d = _load(PATH)
    r = _records(d)["timeout_maximum_holding_horizon"]

    assert r["resolution_status"] == "UNRESOLVED"
    assert r["execution_value"] is None
    assert r["single_value_required"] is True
    assert r["candidate_specific_tuning_allowed"] is False
    assert r["profitability_based_selection_allowed"] is False


def test_prior_generation_values_are_reference_only() -> None:
    d = _load(PATH)

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["generation2_execution_precedent_used_as_authority"] is False
    assert d["implementation_defaults_used_as_authority"] is False


def test_no_execution_value_is_frozen_by_this_authority() -> None:
    d = _load(PATH)

    assert d["execution_values_frozen_by_this_authority"] == 0
    assert all(r["execution_value"] is None for r in d["records"])
    assert all(r["resolution_status"] == "UNRESOLVED" for r in d["records"])


def test_cost_accounting_remains_external_and_outside_this_authority() -> None:
    d = _load(PATH)

    assert d["cost_accounting_governed_by_this_authority"] is False
    assert (
        d["cost_accounting_resolution"]
        == "EXTERNAL_MICROSTRUCTURE_VALUE_RESOLUTION"
    )


def test_only_three_total_execution_fields_remain_unresolved() -> None:
    d = _load(PATH)

    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False


def test_execution_and_historical_evaluation_remain_unauthorized() -> None:
    d = _load(PATH)

    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
