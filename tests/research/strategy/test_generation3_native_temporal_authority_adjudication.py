from __future__ import annotations

import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "34-generation-3-native-temporal-authority-adjudication.json"
)
EXPECTED_M32 = (
    "sha256:f984826b9769d121250f613880366316cc405693e315747986eb3759b362fa6c"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_m34_exists_binds_m32_and_recomputes_identity() -> None:
    document = _load()
    assert document["source_native_numerical_authority_creation_contract_identity"] == EXPECTED_M32
    expected = document.pop("native_temporal_authority_adjudication_identity")
    payload = json.dumps(document, sort_keys=True, separators=(",", ":")).encode()
    assert expected == "sha256:" + hashlib.sha256(payload).hexdigest()


def test_m34_adjudicates_only_timeout_horizon() -> None:
    document = _load()
    assert document["execution_field"] == "timeout_maximum_holding_horizon"
    assert document["scientific_quantity"] == (
        "MAXIMUM_HOLDING_HORIZON_IN_CANONICAL_SOURCE_INTERVALS"
    )
    assert document["required_authority_class"] == (
        "GENERATION3_NATIVE_EX_ANTE_TEMPORAL_AUTHORITY"
    )
    assert document["position_sizing_in_scope"] is False


def test_conceptual_horizon_does_not_supply_unique_interval_count() -> None:
    document = _load()
    assert document["economic_horizon_concept_exists"] is True
    assert document["market_property_determines_unique_interval_count"] is False
    assert document["mechanistic_temporal_scale_available"] is False
    assert document["generation3_native_unique_derivation_available"] is False


def test_m34_rejects_prior_horizon_and_defaults() -> None:
    document = _load()
    assert document["generation1_timeout_horizon_reference"] == "10_SOURCE_BARS"
    assert document["generation1_timeout_horizon_is_authority"] is False
    assert document["implementation_default_is_authority"] is False
    assert document["convenient_round_horizon_is_authority"] is False


def test_m34_is_deterministically_blocked_without_selecting_value() -> None:
    document = _load()
    assert document["adjudication_status"] == "SCIENTIFICALLY_BLOCKED"
    assert document["numerical_authority_status"] == "UNAVAILABLE"
    assert document["selected_value"] is None
    assert document["value_freeze_authorized"] is False
    assert document["timeout_maximum_holding_horizon_resolved"] is False


def test_m34_names_exact_authority_needed_to_unblock() -> None:
    document = _load()
    assert document["unblocking_authority_required"] == (
        "GENERATION3_NATIVE_MECHANISTIC_OR_EXTERNAL_TEMPORAL_POLICY"
    )
    assert document["unblocking_authority_requirements"] == [
        "GENERATION3_NATIVE_SCOPE",
        "HYPOTHESIS_MECHANISM_OR_EXTERNAL_TIME_SCALE_EXPLICIT",
        "EXACTLY_ONE_POSITIVE_INTEGER_SOURCE_INTERVAL_COUNT",
        "DERIVATION_INDEPENDENT_OF_HISTORICAL_STRATEGY_OUTCOMES",
        "FROZEN_BEFORE_HISTORICAL_STRATEGY_EVALUATION",
        "CANONICAL_PROVENANCE_IDENTITY",
    ]


def test_m34_preserves_fail_closed_execution() -> None:
    document = _load()
    assert document["historical_outcome_evidence_used"] is False
    assert document["parameter_search_used"] is False
    assert document["generation3_execution_authorized"] is False
    assert document["historical_evaluation_authorized"] is False
    assert document["validation_mode"] == "FAIL_CLOSED"
