from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "95-generation-3-historical-direction-discovery-protocol.json"
)

M94_IDENTITY = (
    "sha256:2db1b31cb1ce445b5f458b690b92d9463211c1fd4e702acf02ecdef04e7163c0"
)

FAMILY_IDENTITY = (
    "sha256:17c97d579a9893cc5de86a073fd93d24dcd0dbc6150b9acbf14b3adb5be5721a"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("historical_direction_discovery_protocol_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def test_m95_exists():
    assert PATH.exists()


def test_identity_recomputes_exactly():
    d = _load()
    assert d["historical_direction_discovery_protocol_identity"] == _identity(d)


def test_exact_m94_is_bound():
    d = _load()
    assert (
        d["source_direction_discovery_data_separation_readjudication_identity"]
        == M94_IDENTITY
    )


def test_exact_generation3_family_is_bound():
    d = _load()
    assert d["generation3_family_identity"] == FAMILY_IDENTITY
    assert d["generation3_family_size"] == 11


def test_complete_annual_folds_are_exact():
    d = _load()
    assert d["direction_discovery_years"] == list(range(2016, 2026))
    assert d["direction_discovery_fold_count"] == 10
    assert d["partial_years_excluded"] == [2026]


def test_per_fold_estimand_is_exact():
    d = _load()
    assert d["per_fold_score"] == "MEAN_CONDITIONAL_FORWARD_RETURN"
    assert (
        d["forward_return_definition"]
        == "(future_close-entry_close)/entry_close"
    )


def test_family_estimand_is_equal_weight_annual_mean():
    d = _load()
    assert (
        d["family_estimand"]
        == "EQUAL_WEIGHT_MEAN_OF_COMPLETE_ANNUAL_CONDITIONAL_FORWARD_RETURNS"
    )


def test_sign_semantics_are_exact():
    d = _load()
    assert d["positive_effect_semantics"] == "LONG"
    assert d["negative_effect_semantics"] == "SHORT"


def test_exact_sign_flip_test_is_required():
    d = _load()
    assert d["primary_test"] == "EXACT_TWO_SIDED_SIGN_FLIP"
    assert d["null_hypothesis"] == "MEAN_ANNUAL_CONDITIONAL_EFFECT_EQUALS_ZERO"
    assert d["maximum_supported_fold_count"] == 20


def test_multiplicity_is_exact():
    d = _load()
    assert d["multiplicity_method"] == "BENJAMINI_HOCHBERG_FDR"
    assert d["multiplicity_alpha"] == "0.05"
    assert d["multiplicity_family_size"] == 11


def test_direction_decision_rule_is_exact():
    d = _load()
    assert d["long_rule"] == "BH_SIGNIFICANT_AND_ESTIMAND_GT_ZERO"
    assert d["short_rule"] == "BH_SIGNIFICANT_AND_ESTIMAND_LT_ZERO"
    assert (
        d["unresolved_rule"]
        == "NOT_BH_SIGNIFICANT_OR_ESTIMAND_EQUALS_ZERO"
    )


def test_profitability_selection_is_prohibited():
    d = _load()
    assert d["long_short_profitability_comparison_allowed"] is False
    assert d["historical_profitability_ranking_allowed"] is False
    assert d["manual_direction_override_allowed"] is False


def test_direction_is_not_selected_by_protocol_freeze():
    d = _load()
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None


def test_future_validation_remains_untouched():
    d = _load()
    assert d["future_untouched_validation_required"] is True
    assert d["historical_data_confirmatory_validation_eligible"] is False


def test_runtime_remains_blocked():
    d = _load()
    assert d["runtime_invocation_authorized"] is False
    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_result_count"] == 0


def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "HISTORICAL_DIRECTION_DISCOVERY_PROTOCOL_FROZEN_OUTCOMES_NOT_INSPECTED"
    )
