from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "94-generation-3-direction-discovery-data-separation-readjudication.json"
)

M93_IDENTITY = (
    "sha256:73ef1e1ce07a224c3152954c276d36a4f7c01bcef4c067dbf31f3d207e9065f1"
)

G3_FAMILY_IDENTITY = (
    "sha256:17c97d579a9893cc5de86a073fd93d24dcd0dbc6150b9acbf14b3adb5be5721a"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("direction_discovery_data_separation_readjudication_identity")
    raw = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def test_m94_exists():
    assert PATH.exists()


def test_identity_recomputes_exactly():
    d = _load()
    assert (
        d["direction_discovery_data_separation_readjudication_identity"]
        == _identity(d)
    )


def test_exact_m93_is_bound():
    d = _load()
    assert (
        d["source_data_derived_direction_discovery_architecture_readjudication_identity"]
        == M93_IDENTITY
    )


def test_exact_generation3_family_is_bound():
    d = _load()
    assert d["generation3_family_identity"] == G3_FAMILY_IDENTITY
    assert d["generation3_family_size"] == 11


def test_generation3_family_descends_from_historical_canonical_evidence():
    d = _load()
    assert d["generation3_hypotheses_descend_from_canonical_evidence"] is True
    assert d["canonical_evidence_used_historical_outcomes"] is True


def test_existing_historical_range_is_not_untouched_validation():
    d = _load()
    assert d["historical_evidence_range"] == "2015/2016-2026"
    assert d["existing_historical_range_is_independent_validation"] is False


def test_retroactive_split_cannot_create_independent_validation():
    d = _load()
    assert d["retroactive_temporal_split_creates_independent_validation"] is False
    assert d["validation_independence_may_be_recovered_by_relabeling"] is False


def test_existing_data_may_be_used_only_for_direction_discovery_calibration():
    d = _load()
    assert d["existing_historical_data_direction_discovery_eligible"] is True
    assert d["existing_historical_data_confirmatory_validation_eligible"] is False
    assert (
        d["existing_historical_data_scientific_role"]
        == "DIRECTION_DISCOVERY_OR_CALIBRATION_ONLY"
    )


def test_future_validation_must_begin_after_prior_outcome_exposure():
    d = _load()
    assert d["future_untouched_validation_required"] is True
    assert d["future_validation_must_postdate_prior_outcome_exposure"] is True


def test_direction_protocol_must_precede_direction_outcomes():
    d = _load()
    assert d["direction_discovery_protocol_freeze_required"] is True
    assert d["direction_outcomes_inspected_by_this_artifact"] is False


def test_no_direction_is_selected():
    d = _load()
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["economic_direction"] == "UNRESOLVED"


def test_no_validation_or_runtime_is_opened():
    d = _load()
    assert d["validation_outcomes_inspected_by_this_artifact"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["historical_evaluation_invoked_by_this_artifact"] is False


def test_historical_outcomes_remain_zero():
    d = _load()
    assert d["generation3_historical_result_count"] == 0


def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "UNTOUCHED_VALIDATION_NOT_AVAILABLE_REDESIGN_REQUIRED"
    )
