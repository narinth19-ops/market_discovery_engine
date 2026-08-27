import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "46-generation-3-timeout-maximum-holding-horizon-authority-preflight.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_timeout_authority_preflight_exists() -> None:
    assert PATH.exists()


def test_preflight_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("timeout_authority_preflight_identity")
    payload = json.dumps(
        d, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_preflight_binds_exact_predecessors() -> None:
    d = _load()
    assert d["source_native_temporal_authority_adjudication_identity"] == (
        "sha256:423ead3057ed15535129ba762ab123efb32a9e9afe384f5fb529ee2d0f5a4f50"
    )
    assert d["source_explicit_execution_value_resolution_closure_identity"] == (
        "sha256:df4a12e333181db3a7629c0b368b4049a9e62b0868c040214c67cf6e73b56bdd"
    )
    assert d["source_execution_resolution_terminal_closure_identity"] == (
        "sha256:c014e0cbf6bec424bf288225cec27979352fdfa33b57f37e5680d476903ff1a2"
    )
    assert d["source_position_sizing_authority_availability_identity"] == (
        "sha256:2bd4ae1b40c6184582299d395097cf1805e49be848fa5d1c1e651b6053323855"
    )


def test_preflight_governs_exact_timeout_field() -> None:
    d = _load()
    assert d["execution_field"] == "timeout_maximum_holding_horizon"
    assert d["scientific_quantity"] == (
        "MAXIMUM_HOLDING_HORIZON_IN_CANONICAL_SOURCE_INTERVALS"
    )


def test_existing_native_adjudication_is_classification_only() -> None:
    d = _load()
    assert d["native_temporal_adjudication_supplies_numeric_authority"] is False
    assert d["generation3_native_temporal_authority_available"] is False


def test_no_existing_rule_or_protocol_determines_unique_horizon() -> None:
    d = _load()
    assert d["explicit_preregistration_rule_determines_unique_horizon"] is False
    assert d["barrier_protocol_determines_unique_horizon"] is False


def test_prior_generation_and_defaults_are_non_authoritative() -> None:
    d = _load()
    assert d["generation1_timeout_horizon_reference"] == "10_SOURCE_BARS"
    assert d["generation1_timeout_horizon_authoritative_for_g3"] is False
    assert d["implementation_defaults_may_supply_authority"] is False


def test_repository_native_authority_is_insufficient() -> None:
    d = _load()
    assert d["repository_native_timeout_authority_sufficient"] is False
    assert d["preflight_disposition"] == "REPOSITORY_NATIVE_AUTHORITY_INSUFFICIENT"
    assert d["required_authority_class"] == (
        "GENERATION3_NATIVE_MECHANISTIC_OR_EXTERNAL_TEMPORAL_POLICY"
    )


def test_timeout_remains_unselected_and_unfrozen() -> None:
    d = _load()
    assert d["timeout_maximum_holding_horizon_resolved"] is False
    assert d["selected_timeout_maximum_holding_horizon"] is None
    assert d["timeout_value_selected"] is False
    assert d["timeout_value_frozen"] is False


def test_exact_three_execution_blockers_remain() -> None:
    d = _load()
    assert d["remaining_unresolved_execution_fields"] == [
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["remaining_unresolved_execution_field_count"] == 3


def test_preflight_remains_fail_closed() -> None:
    d = _load()
    assert d["historical_outcome_evidence_used"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["validation_mode"] == "FAIL_CLOSED"
