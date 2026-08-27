import hashlib
import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "82-generation-3-direction-authority-availability-adjudication.json"
)

M81_IDENTITY = (
    "sha256:"
    "13cf9a7f33b3ecce09e413720536925676ea12997760143e4abc2926177b6458"
)

REGISTRY_IDENTITY = (
    "sha256:"
    "17c97d579a9893cc5de86a073fd93d24dcd0dbc6150b9acbf14b3adb5be5721a"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def _identity(d: dict) -> str:
    x = dict(d)
    x.pop("direction_authority_availability_adjudication_identity")
    payload = json.dumps(
        x,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def test_m82_exists():
    assert PATH.exists()


def test_identity_recomputes_exactly():
    d = _load()
    assert (
        d["direction_authority_availability_adjudication_identity"]
        == _identity(d)
    )


def test_exact_m81_is_bound():
    d = _load()
    assert d["source_direction_authority_resolution_preflight_identity"] == M81_IDENTITY


def test_exact_frozen_family_is_bound():
    d = _load()
    assert d["generation3_family_identity"] == REGISTRY_IDENTITY
    assert d["authorized_strategy_scope"] == "COMPLETE_FROZEN_GENERATION3_FAMILY"


def test_admissible_authority_classes_are_explicit():
    d = _load()
    assert d["admissible_direction_authority_classes"] == [
        "GENERATION3_EXPLICIT_EX_ANTE_OWNER_DIRECTION_POLICY",
        "EXTERNAL_DOMAIN_DIRECTION_AUTHORITY",
        "GENERATION3_NATIVE_MECHANISTIC_DIRECTION_AUTHORITY",
    ]


def test_result_dependent_direction_authority_is_prohibited():
    d = _load()
    assert d["historical_performance_direction_selection_allowed"] is False
    assert d["historical_outcomes_may_create_direction_authority"] is False


def test_generation1_direction_cannot_be_inherited():
    d = _load()
    assert d["generation1_direction_authoritative_for_generation3"] is False
    assert d["prior_generation_direction_inheritance_allowed"] is False


def test_no_direction_is_selected_by_m82():
    d = _load()
    assert d["direction_selected"] is False
    assert d["selected_direction"] is None
    assert d["selected_direction_authority_class"] is None
    assert d["selected_direction_authority_identity"] is None


def test_availability_is_adjudicated_without_inventing_authority():
    d = _load()
    assert d["direction_authority_availability_adjudicated"] is True
    assert isinstance(d["available_admissible_direction_authorities"], list)


def test_tp_sl_remain_unresolved():
    d = _load()
    assert d["take_profit_atr_multiple_selected"] is False
    assert d["stop_loss_atr_multiple_selected"] is False


def test_runtime_remains_fail_closed():
    d = _load()
    assert d["runtime_invocation_authorized"] is False
    assert d["actual_runtime_invocation_performed"] is False


def test_historical_outcomes_remain_zero():
    d = _load()
    assert d["generation3_historical_outcomes_evaluated"] is False
    assert d["generation3_historical_result_count"] == 0


def test_optimization_remains_prohibited():
    d = _load()
    assert d["optimization_authorized"] is False
    assert d["frozen_parameter_mutation_allowed"] is False


def test_terminal_disposition():
    d = _load()
    assert (
        d["terminal_disposition"]
        == "DIRECTION_AUTHORITY_AVAILABILITY_ADJUDICATED"
    )
