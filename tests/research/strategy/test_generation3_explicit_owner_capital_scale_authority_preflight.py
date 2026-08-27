import hashlib
import json
from pathlib import Path


PATH = Path("docs/strategy-research/generation-3/49-generation-3-explicit-owner-capital-scale-authority-preflight.json")


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_owner_capital_authority_preflight_exists() -> None:
    assert PATH.exists()


def test_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("owner_capital_scale_authority_preflight_identity")
    payload = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_preflight_binds_m44_and_m45() -> None:
    d = _load()
    assert d["source_position_sizing_authority_acquisition_contract_identity"] == "sha256:b5aeee943c099f177f9d32e52be2820ff073a43a5b96fae8c87cd9326587268b"
    assert d["source_position_sizing_authority_availability_adjudication_identity"] == "sha256:2bd4ae1b40c6184582299d395097cf1805e49be848fa5d1c1e651b6053323855"


def test_no_existing_admissible_policy_is_present() -> None:
    d = _load()
    assert d["explicit_generation3_owner_capital_policy_available"] is False
    assert d["external_capital_scale_policy_available"] is False
    assert d["owner_issued_numerical_sizing_decision_available"] is False
    assert d["identified_policy_identity"] is None


def test_required_policy_semantics_match_m44() -> None:
    assert _load()["required_policy_fields"] == [
        "execution_field", "policy_owner_or_issuer_identity", "policy_source_identity",
        "policy_provenance", "effective_date_or_validity_period", "capital_base_definition",
        "sizing_unit", "sizing_magnitude_or_deterministic_formula",
        "applicable_bounds_or_caps", "generation3_execution_mapping",
        "immutable_policy_identity", "result_independence_declaration", "pre_evaluation_freeze",
    ]


def test_owner_must_supply_normative_semantics() -> None:
    d = _load()
    assert d["capital_base_definition_status"] == "OWNER_DECISION_REQUIRED"
    assert d["sizing_unit_status"] == "OWNER_DECISION_REQUIRED"
    assert d["sizing_magnitude_or_formula_status"] == "OWNER_DECISION_REQUIRED"
    assert d["applicable_bounds_or_caps_status"] == "OWNER_DECISION_REQUIRED"


def test_no_value_is_selected_or_inferred() -> None:
    d = _load()
    assert d["selected_position_sizing_magnitude"] is None
    assert d["position_sizing_value_selected"] is False
    assert d["position_sizing_value_frozen"] is False
    assert d["generation2_target_risk_fraction_authoritative_for_g3"] is False
    assert d["implementation_defaults_may_supply_authority"] is False


def test_preflight_allows_contract_work_but_not_evaluation() -> None:
    d = _load()
    assert d["owner_decision_contract_may_be_defined_without_value"] is True
    assert d["owner_decision_required"] is True
    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"] == "FAIL_CLOSED"
