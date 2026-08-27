import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "47-generation-3-timeout-authority-acquisition-contract.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_timeout_authority_acquisition_contract_exists() -> None:
    assert PATH.exists()


def test_contract_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("timeout_authority_acquisition_contract_identity")
    payload = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_contract_binds_preflight_and_native_adjudication() -> None:
    d = _load()
    assert d["source_timeout_authority_preflight_identity"] == (
        "sha256:e8fd85ca7fa690ddec964cd3ca716a3fdf69062a44f67ae5af951b4e887da70c"
    )
    assert d["source_native_temporal_authority_adjudication_identity"] == (
        "sha256:423ead3057ed15535129ba762ab123efb32a9e9afe384f5fb529ee2d0f5a4f50"
    )


def test_contract_governs_exact_field_and_authority_class() -> None:
    d = _load()
    assert d["execution_field"] == "timeout_maximum_holding_horizon"
    assert d["required_authority_class"] == (
        "GENERATION3_NATIVE_MECHANISTIC_OR_EXTERNAL_TEMPORAL_POLICY"
    )
    assert d["admissible_authority_classes"] == [
        "GENERATION3_NATIVE_MECHANISTIC_TEMPORAL_AUTHORITY",
        "EXTERNAL_TEMPORAL_POLICY_AUTHORITY",
    ]


def test_future_authority_fields_are_exact() -> None:
    assert _load()["required_authority_fields"] == [
        "governed_execution_field",
        "authority_owner_or_issuer_identity",
        "authority_source_identity",
        "authority_provenance",
        "effective_date_or_validity_period",
        "hypothesis_mechanism_or_external_time_scale",
        "canonical_source_interval_definition",
        "exactly_one_positive_integer_source_interval_count",
        "generation3_execution_mapping",
        "immutable_authority_identity",
        "historical_result_independence_declaration",
        "pre_historical_evaluation_freeze",
    ]


def test_acquisition_cannot_use_outcomes_or_prior_defaults() -> None:
    d = _load()
    assert d["historical_outcomes_may_supply_authority"] is False
    assert d["parameter_search_allowed"] is False
    assert d["prior_generation_timeout_may_substitute"] is False
    assert d["implementation_defaults_may_supply_authority"] is False


def test_timeout_remains_unresolved() -> None:
    d = _load()
    assert d["timeout_maximum_holding_horizon_resolved"] is False
    assert d["selected_timeout_maximum_holding_horizon"] is None
    assert d["timeout_value_selected"] is False
    assert d["timeout_value_frozen"] is False


def test_exact_three_blockers_and_fail_closed_state_remain() -> None:
    d = _load()
    assert d["remaining_unresolved_execution_fields"] == [
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"] == "FAIL_CLOSED"
