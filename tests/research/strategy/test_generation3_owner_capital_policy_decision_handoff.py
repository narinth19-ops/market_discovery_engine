import hashlib
import json
from pathlib import Path


PATH = Path("docs/strategy-research/generation-3/50-generation-3-owner-capital-policy-decision-handoff.json")


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_owner_capital_policy_decision_handoff_exists() -> None:
    assert PATH.exists()


def test_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("owner_capital_policy_decision_handoff_identity")
    payload = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_handoff_binds_frozen_predecessors() -> None:
    d = _load()
    assert d["source_owner_capital_scale_authority_preflight_identity"] == "sha256:e79277fc5bfdd606560af4dd8bbe6ff4cf4960ca8515ed47fd630057bf5db84f"
    assert d["source_position_sizing_authority_acquisition_contract_identity"] == "sha256:b5aeee943c099f177f9d32e52be2820ff073a43a5b96fae8c87cd9326587268b"


def test_handoff_requires_exact_owner_policy_class_and_field() -> None:
    d = _load()
    assert d["required_policy_class"] == "EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY"
    assert d["execution_field"] == "position_sizing_magnitude"
    assert d["decision_status"] == "OWNER_DECISION_REQUIRED"


def test_owner_response_schema_is_exact() -> None:
    assert _load()["owner_response_required_fields"] == [
        "policy_owner_identity", "policy_source_identity", "policy_provenance",
        "effective_date_or_validity_period", "capital_base_definition", "sizing_unit",
        "sizing_magnitude_or_deterministic_formula", "applicable_bounds_or_caps",
        "generation3_execution_mapping", "result_independence_declaration",
        "pre_evaluation_freeze_declaration",
    ]


def test_capital_semantics_cannot_be_implicit() -> None:
    d = _load()
    assert d["capital_base_definition_must_be_explicit"] is True
    assert d["sizing_unit_must_be_explicit"] is True
    assert d["capital_base_or_unit_default_allowed"] is False
    assert d["generation3_execution_mapping_must_cover_complete_frozen_family"] is True


def test_allowed_value_or_formula_domain_is_fail_closed() -> None:
    d = _load()
    assert d["allowed_value_or_formula_domain"] == {
        "numeric_magnitude": "POSITIVE_FINITE_EXPLICIT_OWNER_VALUE",
        "deterministic_formula": "RESULT_INDEPENDENT_TOTAL_FUNCTION_RETURNING_POSITIVE_FINITE_MAGNITUDE",
    }
    assert d["bounds_or_caps_must_be_explicit_including_explicit_none"] is True


def test_no_normative_decision_is_fabricated() -> None:
    d = _load()
    assert d["selected_capital_base_definition"] is None
    assert d["selected_sizing_unit"] is None
    assert d["selected_position_sizing_magnitude_or_formula"] is None
    assert d["selected_applicable_bounds_or_caps"] is None
    assert d["position_sizing_value_selected"] is False
    assert d["position_sizing_value_frozen"] is False


def test_generation2_and_historical_results_cannot_supply_decision() -> None:
    d = _load()
    assert d["generation2_target_risk_fraction_authoritative_for_g3"] is False
    assert d["historical_outcomes_may_supply_owner_decision"] is False
    assert d["optimization_may_supply_owner_decision"] is False
    assert d["implementation_defaults_may_supply_owner_decision"] is False


def test_handoff_is_terminal_and_fail_closed_until_owner_response() -> None:
    d = _load()
    assert d["non_normative_repository_work_exhausted"] is True
    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
