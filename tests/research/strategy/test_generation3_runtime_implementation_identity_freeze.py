import hashlib
import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "76-generation-3-runtime-implementation-identity-freeze.json"
)

RUNNER = Path(
    "src/research/strategy/"
    "generation3_historical_evaluation_runner.py"
)

MATERIALIZER = Path(
    "src/research/strategy/"
    "generation3_historical_evaluation_result_materializer.py"
)

RESULT_ROOT = Path("results/strategy_research/generation_3")

IDENTITY_FIELD = "runtime_implementation_identity_freeze_identity"

SCENARIOS = [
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


def _sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def test_m76_exists() -> None:
    assert PATH.exists()


def test_identity_recomputes_exactly() -> None:
    d = _load()
    recorded = d.pop(IDENTITY_FIELD)

    raw = json.dumps(
        d,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()

    observed = "sha256:" + hashlib.sha256(raw).hexdigest()
    assert recorded == observed


def test_exact_m73_contract_is_bound() -> None:
    d = _load()

    assert (
        d["source_runtime_adapter_contract_identity"]
        == "sha256:28760f19ed28adbb5c05f6fd10ac51e6bbe30e560e564457debfc99fa76a634e"
    )


def test_exact_runner_implementation_is_frozen() -> None:
    d = _load()

    assert d["runner_path"] == str(RUNNER)
    assert (
        d["runner_sha256"]
        == "sha256:a9d5b513f01033a1e195f34b70934810f5e26e1cdbeb06351ebd012b063e78ec"
    )
    assert d["runner_sha256"] == _sha(RUNNER)


def test_exact_materializer_implementation_is_frozen() -> None:
    d = _load()

    assert d["materializer_path"] == str(MATERIALIZER)
    assert (
        d["materializer_sha256"]
        == "sha256:a5fc1c0bb06add31662c858ec39f18e4e95cec9ab9444ddfc5f5999259a841e1"
    )
    assert d["materializer_sha256"] == _sha(MATERIALIZER)


def test_scientific_primitive_identity_remains_exact() -> None:
    d = _load()

    assert (
        d["scientific_primitive_identity"]
        == "sha256:690b34cfb25850dd12493d2bf997165dde95fb2ed66a3f1f894dd94cbd9b2732"
    )


def test_complete_generation3_family_is_required() -> None:
    d = _load()

    assert (
        d["authorized_strategy_scope"]
        == "COMPLETE_FROZEN_GENERATION3_FAMILY"
    )


def test_position_sizing_remains_exact() -> None:
    d = _load()

    assert d["position_sizing_magnitude"] == "0.001"


def test_timeout_remains_exact() -> None:
    d = _load()

    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"


def test_exact_six_cost_scenarios_remain_bound() -> None:
    d = _load()

    assert d["authorized_cost_scenarios"] == SCENARIOS


def test_runtime_inputs_require_immutable_identity_binding() -> None:
    d = _load()

    assert d["runtime_input_identity_binding_required"] is True
    assert d["runtime_input_identity_mutation_allowed"] is False


def test_canonical_result_destination_must_be_frozen_before_invocation() -> None:
    d = _load()

    assert d["canonical_result_destination_freeze_required"] is True


def test_one_shot_no_overwrite_semantics_are_required() -> None:
    d = _load()

    assert d["one_shot_execution"] is True
    assert d["overwrite_allowed"] is False


def test_m76_does_not_authorize_runtime_invocation() -> None:
    d = _load()

    assert d["runtime_historical_evaluation_invocation_authorized"] is False


def test_optimization_and_parameter_mutation_remain_prohibited() -> None:
    d = _load()

    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["parameter_mutation_allowed"] is False


def test_broker_and_live_execution_remain_outside_scope() -> None:
    d = _load()

    assert d["broker_selection_authorized"] is False
    assert d["live_execution_authorized"] is False


def test_historical_outcomes_remain_zero() -> None:
    d = _load()

    assert d["generation3_historical_result_count"] == 0
    assert d["historical_evaluation_invoked_by_this_artifact"] is False

    files = (
        [p for p in RESULT_ROOT.rglob("*") if p.is_file()]
        if RESULT_ROOT.exists()
        else []
    )
    assert files == []


def test_validation_remains_fail_closed() -> None:
    d = _load()

    assert (
        d["validation_mode"]
        == "FAIL_CLOSED_TO_EXACT_FROZEN_RUNTIME_IMPLEMENTATION"
    )


def test_terminal_disposition_is_exact() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "GENERATION3_RUNTIME_IMPLEMENTATION_IDENTITIES_FROZEN"
    )
