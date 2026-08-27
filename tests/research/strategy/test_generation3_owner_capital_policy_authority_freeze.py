import hashlib
import json
from decimal import Decimal
from pathlib import Path


PATH = Path("docs/strategy-research/generation-3/52-generation-3-owner-capital-policy-authority-freeze.json")
M51 = "sha256:3eec2703482c43b6598d8b55dc05666b83a548076d329e368b2ae9280dd31ea3"


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_authority_freeze_exists() -> None:
    assert PATH.exists()


def test_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("owner_capital_policy_authority_freeze_identity")
    payload = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_freeze_binds_intake_and_policy_source() -> None:
    d = _load()
    assert d["source_owner_capital_policy_decision_intake_identity"] == M51
    assert d["policy_owner_identity"] == "MARKET_DISCOVERY_ENGINE_STRATEGY_OWNER"
    assert d["policy_source_identity"] == "GENERATION3_EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY_V1"
    assert d["authority_class"] == "EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY"


def test_validated_capital_semantics_and_value_are_exact() -> None:
    d = _load()
    assert d["capital_base_definition"] == "Normalized strategy capital base = 1.0 at the Generation-3 accounting boundary; target risk is expressed as a fraction of this normalized capital base per full-risk trade."
    assert d["sizing_unit"] == "fraction_of_normalized_capital_at_full_trade_risk"
    assert d["sizing_magnitude"] == "0.001"
    value = Decimal(d["sizing_magnitude"])
    assert value.is_finite() and value > 0
    assert d["applicable_bounds_or_caps"] is None


def test_complete_family_mapping_is_frozen_without_direction_override() -> None:
    d = _load()
    assert d["complete_frozen_generation3_family_covered"] is True
    assert d["strategy_specific_resizing_allowed"] is False
    assert d["direction_sign_governed_by_separate_frozen_authority"] is True
    assert d["execution_mapping_target"] == "target_risk_fraction = Decimal('0.001')"


def test_scientific_rationale_and_independence_are_validated() -> None:
    d = _load()
    assert d["scientific_rationale"] == "CONSERVATIVE_FIXED_EX_ANTE_SCALE_NORMALIZATION_FOR_PRIMARY_EXPERIMENT"
    assert d["historical_profitability_inspected_for_selection"] is False
    assert d["return_sharpe_drawdown_or_break_even_optimization_used"] is False
    assert d["result_independence_validated"] is True
    assert d["pre_evaluation_freeze_validated"] is True


def test_generation2_is_explicitly_rejected_as_authority() -> None:
    d = _load()
    assert d["generation2_target_risk_fraction_reference"] == "0.001"
    assert d["generation2_target_risk_fraction_authoritative_for_g3"] is False
    assert d["generation2_value_inherited"] is False
    assert d["identical_numeric_value_disposition"] == "COINCIDENTAL_VALUE_MATCH_NEW_GENERATION3_AUTHORITY_REQUIRED_AND_SUPPLIED"


def test_sensitivity_cannot_redefine_primary_authority() -> None:
    d = _load()
    assert d["future_sensitivity_magnitudes"] == ["0.001", "0.0025", "0.005"]
    assert d["future_sensitivity_requires_separate_preregistration"] is True
    assert d["future_sensitivity_results_may_redefine_primary_value"] is False


def test_authority_is_validated_and_immutably_frozen() -> None:
    d = _load()
    assert d["authority_validation_status"] == "VALID"
    assert d["owner_policy_validated"] is True
    assert d["owner_policy_frozen"] is True
    assert d["position_sizing_value_selected"] is True
    assert d["position_sizing_value_frozen"] is True


def test_freeze_does_not_itself_resolve_blocker_or_authorize_evaluation() -> None:
    d = _load()
    assert d["position_sizing_magnitude_resolved"] is False
    assert d["blocker_resolution_closure_required"] is True
    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
