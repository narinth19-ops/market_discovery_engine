from __future__ import annotations

import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "32-generation-3-native-numerical-authority-creation-contract.json"
)
EXPECTED_M31 = (
    "sha256:e7f70264c94f25b3d71471fe7b6646dd696e9da151e86a11b6d0a95282d019bb"
)
EXPECTED_FIELDS = {
    "position_sizing_magnitude",
    "timeout_maximum_holding_horizon",
}


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def _records(document: dict) -> dict[str, dict]:
    records = document["records"]
    assert len(records) == 2
    indexed = {record["execution_field"]: record for record in records}
    assert set(indexed) == EXPECTED_FIELDS
    return indexed


def test_m32_contract_exists_and_binds_m31() -> None:
    document = _load()
    assert document["source_numerical_authority_adjudication_identity"] == EXPECTED_M31
    assert document["authority_status"] == "NATIVE_NUMERICAL_AUTHORITY_CREATION_RULE_FROZEN"


def test_m32_identity_recomputes_exactly() -> None:
    document = _load()
    expected = document.pop("native_numerical_authority_creation_contract_identity")
    payload = json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    assert expected == "sha256:" + hashlib.sha256(payload).hexdigest()


def test_m32_governs_exactly_two_direction_independent_fields() -> None:
    document = _load()
    assert set(_records(document)) == EXPECTED_FIELDS
    assert document["governed_execution_field_count"] == 2
    assert document["direction_dependent_execution_in_scope"] is False
    assert document["cost_accounting_in_scope"] is False


def test_m32_freezes_common_sufficiency_requirements() -> None:
    requirements = _load()["numerical_authority_sufficiency_requirements"]
    assert requirements == [
        "GENERATION3_NATIVE",
        "EX_ANTE_BEFORE_HISTORICAL_STRATEGY_EVALUATION",
        "SCIENTIFIC_QUANTITY_EXPLICIT",
        "UNIT_AND_ADMISSIBLE_DOMAIN_EXPLICIT",
        "SCIENTIFIC_RATIONALE_EXPLICIT",
        "PROVENANCE_IDENTITY_EXPLICIT",
        "DETERMINISTIC_DERIVATION_EXPLICIT",
        "EXACTLY_ONE_ADMISSIBLE_VALUE",
        "CANONICAL_IDENTITY_VERIFIABLE",
    ]


def test_position_scale_creation_requires_native_ex_ante_scale_authority() -> None:
    record = _records(_load())["position_sizing_magnitude"]
    assert record["scientific_quantity"] == "COMMON_FAMILY_POSITION_SCALE_MAGNITUDE"
    assert record["required_authority_class"] == (
        "GENERATION3_NATIVE_EX_ANTE_SCALE_AUTHORITY"
    )
    assert record["admissible_domain"] == "POSITIVE_FINITE_DECIMAL"
    assert record["unique_value_required"] is True
    assert record["capital_risk_preference_is_market_inference"] is False


def test_timeout_creation_requires_native_ex_ante_temporal_authority() -> None:
    record = _records(_load())["timeout_maximum_holding_horizon"]
    assert record["scientific_quantity"] == (
        "MAXIMUM_HOLDING_HORIZON_IN_CANONICAL_SOURCE_INTERVALS"
    )
    assert record["required_authority_class"] == (
        "GENERATION3_NATIVE_EX_ANTE_TEMPORAL_AUTHORITY"
    )
    assert record["admissible_domain"] == "POSITIVE_INTEGER_SOURCE_INTERVALS"
    assert record["unique_value_required"] is True
    assert record["mechanistic_temporal_scale_required"] is True


def test_m32_prohibits_all_outcome_conditioned_authority_sources() -> None:
    document = _load()
    prohibited = document["prohibited_numerical_authority_sources"]
    assert set(prohibited) == {
        "HISTORICAL_STRATEGY_OUTCOMES",
        "PROFITABILITY",
        "SHARPE_RATIO",
        "DRAWDOWN",
        "WIN_RATE",
        "PROFIT_FACTOR",
        "HISTORICAL_OUTCOME_COMPARISON",
        "PARAMETER_SWEEP",
        "PARAMETER_OPTIMIZATION",
        "GRID_SEARCH",
        "RETROSPECTIVE_SENSITIVITY_SELECTION",
        "PRIOR_GENERATION_NUMERICAL_VALUE",
        "IMPLEMENTATION_DEFAULT",
    }


def test_m32_does_not_select_or_freeze_values() -> None:
    document = _load()
    for record in _records(document).values():
        assert record["selected_value"] is None
        assert record["numerical_authority_currently_sufficient"] is False
        assert record["value_freeze_authorized"] is False
    assert document["values_selected_by_this_contract"] == 0
    assert document["generation3_execution_authorized"] is False
    assert document["historical_evaluation_authorized"] is False


def test_m32_preserves_cost_direction_and_fail_closed_boundaries() -> None:
    document = _load()
    assert document["cost_accounting_authority_class"] == (
        "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY"
    )
    assert document["cost_accounting_resolution_status"] == "UNRESOLVED"
    assert document["direction_dependent_execution_authorized"] is False
    assert document["direction_dependent_execution_resolution"] == (
        "REQUIRES_RESOLVED_DIRECTION_FIRST"
    )
    assert document["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert document["generation3_optimization"] == "NOT_AUTHORIZED"
    assert document["validation_mode"] == "FAIL_CLOSED"
