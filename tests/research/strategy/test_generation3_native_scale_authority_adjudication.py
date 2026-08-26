from __future__ import annotations

import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "33-generation-3-native-scale-authority-adjudication.json"
)
EXPECTED_M32 = (
    "sha256:f984826b9769d121250f613880366316cc405693e315747986eb3759b362fa6c"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_m33_exists_binds_m32_and_recomputes_identity() -> None:
    document = _load()
    assert document["source_native_numerical_authority_creation_contract_identity"] == EXPECTED_M32
    expected = document.pop("native_scale_authority_adjudication_identity")
    payload = json.dumps(document, sort_keys=True, separators=(",", ":")).encode()
    assert expected == "sha256:" + hashlib.sha256(payload).hexdigest()


def test_m33_adjudicates_only_position_sizing_magnitude() -> None:
    document = _load()
    assert document["execution_field"] == "position_sizing_magnitude"
    assert document["scientific_quantity"] == "COMMON_FAMILY_POSITION_SCALE_MAGNITUDE"
    assert document["required_authority_class"] == (
        "GENERATION3_NATIVE_EX_ANTE_SCALE_AUTHORITY"
    )
    assert document["timeout_horizon_in_scope"] is False


def test_market_property_evidence_cannot_determine_capital_risk_preference() -> None:
    document = _load()
    assert document["market_property_determines_unique_magnitude"] is False
    assert document["capital_risk_preference_is_external_to_market_property"] is True
    assert document["normalization_convention_is_unique"] is False
    assert document["generation3_native_unique_derivation_available"] is False


def test_m33_rejects_prior_risk_and_unit_defaults() -> None:
    document = _load()
    assert document["generation2_target_risk_fraction_reference"] == "0.001"
    assert document["generation2_target_risk_fraction_is_authority"] is False
    assert document["unit_position_default_is_authority"] is False
    assert document["implementation_default_is_authority"] is False


def test_m33_is_deterministically_blocked_without_selecting_value() -> None:
    document = _load()
    assert document["adjudication_status"] == "SCIENTIFICALLY_BLOCKED"
    assert document["numerical_authority_status"] == "UNAVAILABLE"
    assert document["selected_value"] is None
    assert document["value_freeze_authorized"] is False
    assert document["position_sizing_magnitude_resolved"] is False


def test_m33_names_exact_authority_needed_to_unblock() -> None:
    document = _load()
    assert document["unblocking_authority_required"] == (
        "EXPLICIT_EX_ANTE_OWNER_OR_EXTERNAL_CAPITAL_SCALE_POLICY"
    )
    assert document["unblocking_authority_requirements"] == [
        "GENERATION3_NATIVE_SCOPE",
        "SCIENTIFIC_QUANTITY_AND_UNIT_BOUND",
        "EXACTLY_ONE_POSITIVE_FINITE_DECIMAL",
        "CAPITAL_OR_REPRESENTATION_PREFERENCE_EXPLICIT",
        "FROZEN_BEFORE_HISTORICAL_STRATEGY_EVALUATION",
        "CANONICAL_PROVENANCE_IDENTITY",
    ]


def test_m33_preserves_fail_closed_execution() -> None:
    document = _load()
    assert document["historical_outcome_evidence_used"] is False
    assert document["parameter_search_used"] is False
    assert document["generation3_execution_authorized"] is False
    assert document["historical_evaluation_authorized"] is False
    assert document["validation_mode"] == "FAIL_CLOSED"
