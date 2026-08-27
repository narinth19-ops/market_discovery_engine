import hashlib
import json
from decimal import Decimal
from pathlib import Path


PATH = Path("docs/strategy-research/generation-3/51-generation-3-owner-capital-policy-decision-intake.json")


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_owner_decision_intake_exists() -> None:
    assert PATH.exists()


def test_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("owner_capital_policy_decision_intake_identity")
    payload = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_intake_binds_exact_m49_and_m50_predecessors() -> None:
    d = _load()
    assert d["source_owner_capital_scale_authority_preflight_identity"] == "sha256:e79277fc5bfdd606560af4dd8bbe6ff4cf4960ca8515ed47fd630057bf5db84f"
    assert d["source_owner_capital_policy_decision_handoff_identity"] == "sha256:06b64917dcab752f774bef45a388133cf148a118bad67d12059d367224c43258"


def test_exact_owner_decision_is_intaked() -> None:
    d = _load()
    assert d["authority_class"] == "EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY"
    assert d["execution_field"] == "position_sizing_magnitude"
    assert d["owner_decision"] == {
        "policy_owner_identity": "MARKET_DISCOVERY_ENGINE_STRATEGY_OWNER",
        "policy_source_identity": "GENERATION3_EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY_V1",
        "policy_provenance": "Explicit Generation-3 owner policy declared before Generation-3 historical evaluation; not inherited from Generation-2 and not selected from historical outcomes.",
        "effective_date_or_validity_period": "Effective for the complete frozen Generation-3 primary historical evaluation until superseded by a separately preregistered future authority before any affected evaluation.",
        "capital_base_definition": "Normalized strategy capital base = 1.0 at the Generation-3 accounting boundary; target risk is expressed as a fraction of this normalized capital base per full-risk trade.",
        "sizing_unit": "fraction_of_normalized_capital_at_full_trade_risk",
        "sizing_magnitude_or_deterministic_formula": "0.001",
        "applicable_bounds_or_caps": None,
        "generation3_execution_mapping": "For every strategy in the complete frozen Generation-3 family, map the common positive position-sizing magnitude to target_risk_fraction = Decimal('0.001'); direction sign remains governed by separate frozen direction authority. No strategy-specific resizing, parameter search, or outcome-conditioned scaling is permitted.",
        "result_independence_declaration": True,
        "pre_evaluation_freeze_declaration": True,
    }


def test_magnitude_is_positive_finite_decimal() -> None:
    value = Decimal(_load()["owner_decision"]["sizing_magnitude_or_deterministic_formula"])
    assert value.is_finite() and value > 0
    assert value == Decimal("0.001")


def test_primary_and_future_sensitivity_boundaries_are_explicit() -> None:
    d = _load()
    assert d["primary_experiment_position_sizing_magnitude"] == "0.001"
    assert d["future_sensitivity_experiment"] == {
        "status": "OUTSIDE_PRIMARY_EXPERIMENT_NOT_AUTHORIZED_BY_THIS_INTAKE",
        "preregistration_required": True,
        "candidate_magnitudes": ["0.001", "0.0025", "0.005"],
        "results_may_redefine_primary_value": False,
    }


def test_generation2_numeric_equality_is_coincidental_not_authority() -> None:
    d = _load()
    assert d["generation2_target_risk_fraction_reference"] == "0.001"
    assert d["generation2_target_risk_fraction_authoritative_for_g3"] is False
    assert d["numeric_equality_with_generation2_is_coincidental"] is True
    assert d["generation3_authority_source"] == "GENERATION3_EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY_V1"


def test_intake_does_not_skip_validation_or_freeze() -> None:
    d = _load()
    assert d["decision_intake_status"] == "RECEIVED_PENDING_VALIDATION_AND_IDENTITY_FREEZE"
    assert d["owner_policy_validated"] is False
    assert d["owner_policy_frozen"] is False
    assert d["position_sizing_magnitude_resolved"] is False
    assert d["remaining_unresolved_execution_field_count"] == 3


def test_intake_remains_fail_closed() -> None:
    d = _load()
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["validation_mode"] == "FAIL_CLOSED"
