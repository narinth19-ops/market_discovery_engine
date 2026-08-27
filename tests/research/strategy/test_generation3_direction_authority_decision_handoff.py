from pathlib import Path
import hashlib
import json

PATH = Path(
    "docs/strategy-research/generation-3/"
    "84-generation-3-direction-authority-decision-handoff.json"
)

M83_IDENTITY = (
    "sha256:0db78c2f15154e4dd2f5ccb4a67e9b42cffb1340eee8da8110174106eb34d909"
)
FAMILY_IDENTITY = (
    "sha256:17c97d579a9893cc5de86a073fd93d24dcd0dbc6150b9acbf14b3adb5be5721a"
)

ADMISSIBLE_CLASSES = [
    "EXPLICIT_EX_ANTE_OWNER_DIRECTION_POLICY",
    "EXTERNAL_DOMAIN_DIRECTION_AUTHORITY",
    "GENERATION3_NATIVE_MECHANISTIC_DIRECTION_AUTHORITY",
]


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop("direction_authority_decision_handoff_identity")
    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_m84_exists() -> None:
    assert PATH.exists()


def test_identity_recomputes_exactly() -> None:
    d = _load()
    assert d["direction_authority_decision_handoff_identity"] == _identity(d)


def test_exact_m83_contract_is_bound() -> None:
    d = _load()
    assert d["source_direction_authority_acquisition_contract_identity"] == M83_IDENTITY


def test_complete_frozen_family_is_bound() -> None:
    d = _load()
    assert d["generation3_family_identity"] == FAMILY_IDENTITY
    assert d["generation3_family_size"] == 11
    assert d["complete_frozen_generation3_family_required"] is True


def test_admissible_authority_classes_are_exact() -> None:
    d = _load()
    assert d["admissible_direction_authority_classes"] == ADMISSIBLE_CLASSES


def test_handoff_requires_exact_authority_provenance() -> None:
    d = _load()
    assert d["authority_identity_required"] is True
    assert d["authority_provenance_required"] is True
    assert d["authority_effective_date_or_validity_period_required"] is True


def test_authority_must_be_ex_ante_and_result_independent() -> None:
    d = _load()
    assert d["authority_must_predate_historical_evaluation"] is True
    assert d["result_independence_required"] is True
    assert d["historical_outcomes_may_create_direction_authority"] is False
    assert d["historical_performance_direction_selection_allowed"] is False


def test_prior_generation_direction_cannot_substitute() -> None:
    d = _load()
    assert d["generation1_direction_inheritance_allowed"] is False
    assert d["prior_generation_direction_may_substitute"] is False


def test_handoff_does_not_select_direction() -> None:
    d = _load()
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["economic_direction"] == "UNRESOLVED"


def test_handoff_requires_external_decision_input() -> None:
    d = _load()
    assert d["direction_authority_decision_required"] is True
    assert d["direction_authority_decision_received"] is False
    assert d["selected_direction_authority_class"] is None
    assert d["selected_direction_authority_identity"] is None


def test_direction_dependent_execution_remains_blocked() -> None:
    d = _load()
    assert d["direction_dependent_execution_authorized"] is False
    assert d["runtime_invocation_authorized"] is False


def test_no_historical_execution_or_result() -> None:
    d = _load()
    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_result_count"] == 0


def test_validation_remains_fail_closed() -> None:
    d = _load()
    assert (
        d["validation_mode"]
        == "FAIL_CLOSED_PENDING_ADMISSIBLE_DIRECTION_AUTHORITY_DECISION"
    )


def test_terminal_disposition_is_exact() -> None:
    d = _load()
    assert (
        d["terminal_disposition"]
        == "DIRECTION_AUTHORITY_DECISION_HANDOFF_FROZEN"
    )
