import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "56-generation-3-timeout-owner-temporal-policy-decision-preflight.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_m56_exists() -> None:
    assert PATH.exists()


def test_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("timeout_owner_temporal_policy_decision_preflight_identity")
    payload = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_exact_timeout_chain_is_bound() -> None:
    d = _load()
    assert d["source_timeout_authority_preflight_identity"] == "sha256:e8fd85ca7fa690ddec964cd3ca716a3fdf69062a44f67ae5af951b4e887da70c"
    assert d["source_timeout_authority_acquisition_contract_identity"] == "sha256:46ca4fed4572ba69f0b58fd81e8e0b73020eaa973352f65066045d628ea255de"
    assert d["source_timeout_authority_availability_adjudication_identity"] == "sha256:d5e037453bcedb4e868625882e7ef3d73e4e31798fe45bd17e81ca1131e03ef1"


def test_no_native_derivation_was_created_by_m55() -> None:
    d = _load()
    assert d["source_cost_architecture_freeze_identity"] == "sha256:2adbe0a267a8e8ae0d703bd121398f6ce12ed27b221f9f1b4ccf556ec91be2be"
    assert d["m55_creates_temporal_mechanism"] is False
    assert d["deterministic_native_timeout_derivable"] is False
    assert d["repository_native_timeout_resolution_remains_exhausted"] is True


def test_owner_decision_options_are_exact() -> None:
    d = _load()
    assert d["admissible_next_authority_paths"] == [
        "EXPLICIT_EX_ANTE_OWNER_TEMPORAL_POLICY",
        "EXTERNAL_TEMPORAL_POLICY_AUTHORITY",
    ]
    assert d["owner_path_is_external_to_repository_native_mechanism"] is True
    assert d["owner_decision_required"] is True


def test_minimum_owner_decision_schema_is_complete() -> None:
    assert _load()["minimum_owner_decision_schema"] == [
        "governed_execution_field",
        "authority_owner_identity",
        "authority_source_identity",
        "authority_provenance",
        "effective_date_or_validity_period",
        "ex_ante_mechanistic_or_temporal_rationale",
        "canonical_source_interval_definition",
        "exactly_one_positive_integer_source_interval_count",
        "generation3_execution_mapping",
        "historical_result_independence_declaration",
        "pre_historical_evaluation_freeze_declaration",
    ]


def test_no_timeout_value_is_chosen_or_inherited() -> None:
    d = _load()
    assert d["selected_timeout_maximum_holding_horizon"] is None
    assert d["timeout_value_selected"] is False
    assert d["timeout_value_frozen"] is False
    assert d["generation1_10_source_bars_authoritative"] is False
    assert d["implementation_defaults_may_supply_authority"] is False
    assert d["historical_outcomes_may_supply_authority"] is False


def test_position_sizing_cost_blocker_and_fail_closed_state_are_preserved() -> None:
    d = _load()
    assert d["position_sizing_magnitude"] == "0.001"
    assert d["position_sizing_authority"] == "GENERATION3_EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY_V1"
    assert d["cost_accounting_transaction_cost_authority_status"] == "UNRESOLVED_OUT_OF_SCOPE"
    assert d["remaining_unresolved_execution_fields"] == [
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"] == "FAIL_CLOSED"
