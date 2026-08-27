import hashlib
import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "77-generation-3-runtime-input-and-result-destination-preflight.json"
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


def _identity(document: dict) -> str:
    d = dict(document)
    d.pop("runtime_input_and_result_destination_preflight_identity")
    payload = json.dumps(
        d,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def test_m77_exists() -> None:
    assert PATH.exists()


def test_identity_recomputes_exactly() -> None:
    d = _load()
    assert (
        d["runtime_input_and_result_destination_preflight_identity"]
        == _identity(d)
    )


def test_exact_m76_runtime_implementation_freeze_is_bound() -> None:
    d = _load()
    assert (
        d["source_runtime_implementation_identity_freeze_identity"]
        == M76_IDENTITY
    )


def test_runtime_input_artifacts_require_exact_path_and_sha256_binding() -> None:
    d = _load()

    assert d["runtime_input_identity_binding_required"] is True
    assert d["runtime_input_artifacts_frozen"] is True

    inputs = d["runtime_input_artifacts"]
    assert isinstance(inputs, list)
    assert len(inputs) > 0

    for item in inputs:
        assert set(item) == {"path", "sha256"}
        assert isinstance(item["path"], str)
        assert item["path"]
        assert item["sha256"].startswith("sha256:")
        assert len(item["sha256"]) == 71


def test_complete_frozen_generation3_family_identity_is_bound() -> None:
    d = _load()

    assert (
        d["authorized_strategy_scope"]
        == "COMPLETE_FROZEN_GENERATION3_FAMILY"
    )
    assert d["generation3_family_identity"] is not None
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


def test_canonical_result_destination_is_frozen() -> None:
    d = _load()

    assert d["canonical_result_destination_frozen"] is True
    assert (
        d["canonical_result_destination"]
        == "results/strategy_research/generation_3/"
        "historical_evaluation_result.json"
    )


def test_result_schema_is_deterministic_and_frozen() -> None:
    d = _load()

    assert d["deterministic_result_schema_required"] is True
    assert d["result_schema_frozen"] is True
    assert isinstance(d["result_schema"], list)
    assert len(d["result_schema"]) > 0


def test_result_identity_computation_is_required() -> None:
    d = _load()

    assert d["result_identity_required"] is True
    assert (
        d["result_identity_algorithm"]
        == "SHA256_CANONICAL_JSON_SORT_KEYS_COMPACT_SEPARATORS"
    )


def test_one_shot_and_no_overwrite_are_exact() -> None:
    d = _load()

    assert d["one_shot_execution"] is True
    assert d["overwrite_allowed"] is False
    assert d["existing_destination_must_fail_closed"] is True


def test_runtime_invocation_is_still_not_authorized() -> None:
    d = _load()

    assert d["runtime_invocation_authorized"] is False
    assert d["historical_evaluation_invoked_by_this_artifact"] is False


def test_historical_outcomes_remain_zero() -> None:
    d = _load()

    assert d["generation3_historical_outcomes_evaluated"] is False
    assert d["generation3_historical_result_count"] == 0

    root = Path("results/strategy_research/generation_3")
    files = [p for p in root.rglob("*") if p.is_file()] if root.exists() else []
    assert files == []


def test_optimization_and_parameter_mutation_remain_prohibited() -> None:
    d = _load()

    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["optimization_authorized"] is False
    assert d["frozen_parameter_mutation_allowed"] is False


def test_broker_and_live_execution_remain_outside_scope() -> None:
    d = _load()

    assert d["broker_selected"] is False
    assert d["broker_selection_authorized"] is False
    assert d["live_execution_authorized"] is False


def test_validation_remains_fail_closed() -> None:
    d = _load()

    assert (
        d["validation_mode"]
        == "FAIL_CLOSED_TO_EXACT_RUNTIME_INPUT_AND_RESULT_DESTINATION_SCOPE"
    )


def test_terminal_disposition_is_preflight_frozen() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "GENERATION3_RUNTIME_INPUT_AND_RESULT_DESTINATION_PREFLIGHT_FROZEN"
    )
    assert d["separate_runtime_execution_authorization_required"] is True
