import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "48-generation-3-timeout-authority-availability-adjudication.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_timeout_authority_availability_adjudication_exists() -> None:
    assert PATH.exists()


def test_adjudication_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("timeout_authority_availability_adjudication_identity")
    payload = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_adjudication_binds_exact_timeout_chain() -> None:
    d = _load()
    assert d["source_timeout_authority_preflight_identity"] == (
        "sha256:e8fd85ca7fa690ddec964cd3ca716a3fdf69062a44f67ae5af951b4e887da70c"
    )
    assert d["source_timeout_authority_acquisition_contract_identity"] == (
        "sha256:46ca4fed4572ba69f0b58fd81e8e0b73020eaa973352f65066045d628ea255de"
    )


def test_no_admissible_timeout_authority_is_available() -> None:
    d = _load()
    assert d["repository_native_mechanistic_temporal_authority_available"] is False
    assert d["repository_external_temporal_policy_authority_available"] is False
    assert d["admissible_timeout_authority_available"] is False
    assert d["selected_timeout_authority_class"] is None
    assert d["selected_timeout_authority_identity"] is None


def test_terminal_feature_disposition_is_external_authority_blocked() -> None:
    d = _load()
    assert d["timeout_authority_availability_status"] == (
        "TIMEOUT_AUTHORITY_NOT_AVAILABLE"
    )
    assert d["timeout_feature_terminal_disposition"] == (
        "FAIL_CLOSED_EXTERNAL_OR_OWNER_AUTHORITY_REQUIRED"
    )
    assert d["repository_native_resolution_exhausted"] is True
    assert d["required_authority_class"] == (
        "GENERATION3_NATIVE_MECHANISTIC_OR_EXTERNAL_TEMPORAL_POLICY"
    )


def test_timeout_value_remains_unresolved() -> None:
    d = _load()
    assert d["timeout_maximum_holding_horizon_resolved"] is False
    assert d["selected_timeout_maximum_holding_horizon"] is None
    assert d["timeout_value_selected"] is False
    assert d["timeout_value_frozen"] is False


def test_future_authority_must_be_independent_and_frozen() -> None:
    d = _load()
    assert d["future_authority_historical_result_independence_required"] is True
    assert d["future_authority_pre_evaluation_freeze_required"] is True
    assert d["future_authority_immutable_identity_required"] is True
    assert d["future_authority_exact_positive_integer_required"] is True


def test_prior_values_and_outcomes_remain_prohibited() -> None:
    d = _load()
    assert d["generation1_timeout_horizon_authoritative_for_g3"] is False
    assert d["implementation_defaults_may_supply_authority"] is False
    assert d["historical_outcomes_may_create_timeout_authority"] is False
    assert d["timeout_parameter_search_allowed"] is False


def test_exact_three_blockers_remain() -> None:
    d = _load()
    assert d["remaining_unresolved_execution_fields"] == [
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["remaining_unresolved_execution_field_count"] == 3


def test_execution_and_historical_evaluation_remain_unauthorized() -> None:
    d = _load()
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
