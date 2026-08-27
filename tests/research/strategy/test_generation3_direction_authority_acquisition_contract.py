import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "83-generation-3-direction-authority-acquisition-contract.json"
)

M82_IDENTITY = (
    "sha256:"
    "d0ad58b056e25e158ac06e4d8947bab3d420bf3c461c7ca23251bb86bcb161bd"
)

REGISTRY_IDENTITY = (
    "sha256:"
    "17c97d579a9893cc5de86a073fd93d24dcd0dbc6150b9acbf14b3adb5be5721a"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def _identity(d: dict) -> str:
    x = dict(d)
    x.pop("direction_authority_acquisition_contract_identity")
    payload = json.dumps(
        x,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def test_m83_exists():
    assert PATH.exists()


def test_identity_recomputes_exactly():
    d = _load()
    assert d["direction_authority_acquisition_contract_identity"] == _identity(d)


def test_exact_m82_is_bound():
    d = _load()
    assert (
        d["source_direction_authority_availability_adjudication_identity"]
        == M82_IDENTITY
    )


def test_exact_frozen_generation3_family_is_bound():
    d = _load()
    assert d["generation3_family_identity"] == REGISTRY_IDENTITY
    assert d["generation3_family_size"] == 11
    assert (
        d["authorized_strategy_scope"]
        == "COMPLETE_FROZEN_GENERATION3_FAMILY"
    )


def test_admissible_authority_classes_are_explicit():
    d = _load()

    assert d["admissible_direction_authority_classes"] == [
        "EXPLICIT_EX_ANTE_OWNER_DIRECTION_POLICY",
        "EXTERNAL_DOMAIN_DIRECTION_AUTHORITY",
        "GENERATION3_NATIVE_MECHANISTIC_DIRECTION_AUTHORITY",
    ]


def test_authority_requires_exact_provenance_and_identity():
    d = _load()

    assert d["authority_identity_required"] is True
    assert d["authority_provenance_required"] is True
    assert d["authority_effective_date_or_validity_period_required"] is True
    assert d["authority_must_predate_historical_evaluation"] is True


def test_direction_authority_must_be_result_independent():
    d = _load()

    assert d["result_independence_required"] is True
    assert d["historical_performance_direction_selection_allowed"] is False
    assert d["historical_outcomes_may_create_direction_authority"] is False


def test_generation1_direction_cannot_be_inherited():
    d = _load()

    assert d["generation1_direction_inheritance_allowed"] is False
    assert d["prior_generation_direction_may_substitute"] is False


def test_contract_does_not_select_direction():
    d = _load()

    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["economic_direction"] == "UNRESOLVED"


def test_tp_sl_remain_unresolved():
    d = _load()

    assert d["take_profit_atr_multiple_selected"] is False
    assert d["take_profit_atr_multiple"] is None
    assert d["stop_loss_atr_multiple_selected"] is False
    assert d["stop_loss_atr_multiple"] is None


def test_runtime_remains_fail_closed():
    d = _load()

    assert d["runtime_invocation_authorized"] is False
    assert d["direction_dependent_execution_authorized"] is False


def test_historical_outcomes_remain_zero():
    d = _load()

    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_result_count"] == 0
    assert not RESULT.exists()


def test_validation_is_fail_closed():
    d = _load()

    assert (
        d["validation_mode"]
        == "FAIL_CLOSED_UNTIL_ADMISSIBLE_DIRECTION_AUTHORITY_ACQUIRED"
    )


def test_terminal_disposition():
    d = _load()

    assert (
        d["terminal_disposition"]
        == "DIRECTION_AUTHORITY_ACQUISITION_CONTRACT_FROZEN"
    )
