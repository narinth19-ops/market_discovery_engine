import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "78-generation-3-runtime-historical-evaluation-execution-authorization.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M77_IDENTITY = (
    "sha256:20de2f76dad62794afa6023e535b64a983098d1ea22e982802a94c115680169c"
)

M76_IDENTITY = (
    "sha256:f60e1b5f8d236aea424e42fcd5246235f6724d4354f45f23480b58da20eb93b1"
)

EXPECTED_COST_SCENARIOS = [
    "S00_EXPLICIT_ZERO",
    "S01_SPREAD",
    "S02_COMMISSION",
    "S03_SLIPPAGE",
    "S04_FINANCING",
    "S05_JOINT",
]


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def _identity(d: dict) -> str:
    payload = dict(d)
    payload.pop(
        "runtime_historical_evaluation_execution_authorization_identity"
    )
    canonical = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    return "sha256:" + hashlib.sha256(canonical).hexdigest()


def test_m78_exists() -> None:
    assert PATH.exists()


def test_identity_recomputes_exactly() -> None:
    d = _load()
    assert (
        d["runtime_historical_evaluation_execution_authorization_identity"]
        == _identity(d)
    )


def test_exact_m77_preflight_is_bound() -> None:
    d = _load()
    assert (
        d["source_runtime_input_and_result_destination_preflight_identity"]
        == M77_IDENTITY
    )


def test_exact_m76_runtime_implementation_freeze_remains_bound() -> None:
    d = _load()
    assert (
        d["source_runtime_implementation_identity_freeze_identity"]
        == M76_IDENTITY
    )


def test_authorized_scope_is_exact_complete_frozen_family() -> None:
    d = _load()

    assert (
        d["authorized_strategy_scope"]
        == "COMPLETE_FROZEN_GENERATION3_FAMILY"
    )
    assert d["generation3_family_identity"].startswith("sha256:")


def test_position_sizing_remains_exact() -> None:
    d = _load()
    assert d["position_sizing_magnitude"] == "0.001"


def test_timeout_remains_exact() -> None:
    d = _load()
    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"


def test_exact_six_cost_scenarios_remain_bound() -> None:
    d = _load()
    assert d["authorized_cost_scenarios"] == EXPECTED_COST_SCENARIOS


def test_runtime_inputs_are_immutable_and_frozen() -> None:
    d = _load()

    assert d["runtime_input_artifacts_frozen"] is True
    assert d["runtime_input_identity_binding_required"] is True
    assert d["runtime_input_mutation_allowed"] is False
    assert len(d["runtime_input_artifacts"]) > 0


def test_canonical_result_destination_remains_exact() -> None:
    d = _load()

    assert (
        d["canonical_result_destination"]
        == "results/strategy_research/generation_3/"
        "historical_evaluation_result.json"
    )
    assert d["canonical_result_destination_frozen"] is True


def test_one_shot_no_overwrite_semantics_remain_exact() -> None:
    d = _load()

    assert d["one_shot_execution"] is True
    assert d["overwrite_allowed"] is False
    assert d["existing_destination_must_fail_closed"] is True


def test_execution_authority_predates_first_result() -> None:
    d = _load()

    assert d["authorization_must_predate_first_result"] is True
    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_outcomes_evaluated"] is False
    assert d["generation3_historical_result_count"] == 0
    assert not RESULT.exists()


def test_runtime_historical_evaluation_is_now_authorized_only_for_exact_scope() -> None:
    d = _load()

    assert d["runtime_invocation_authorized"] is True
    assert (
        d["generation3_historical_evaluation"]
        == "AUTHORIZED_FOR_ONE_SHOT_FROZEN_PRIMARY_SCIENTIFIC_RUNTIME_INVOCATION"
    )


def test_optimization_remains_prohibited() -> None:
    d = _load()

    assert d["optimization_authorized"] is False
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["frozen_parameter_mutation_allowed"] is False


def test_broker_and_live_execution_remain_outside_scope() -> None:
    d = _load()

    assert d["broker_selected"] is False
    assert d["broker_selection_authorized"] is False
    assert d["live_execution_authorized"] is False


def test_result_creation_requires_separate_actual_invocation() -> None:
    d = _load()

    assert d["actual_runtime_invocation_performed"] is False
    assert d["separate_actual_runtime_invocation_required"] is True
    assert d["generation3_historical_result_count"] == 0


def test_validation_remains_fail_closed() -> None:
    d = _load()

    assert (
        d["validation_mode"]
        == "FAIL_CLOSED_TO_EXACT_AUTHORIZED_ONE_SHOT_RUNTIME_SCOPE"
    )


def test_terminal_disposition_is_authorized_not_invoked() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "GENERATION3_RUNTIME_HISTORICAL_EVALUATION_EXECUTION_AUTHORIZED_NOT_INVOKED"
    )
