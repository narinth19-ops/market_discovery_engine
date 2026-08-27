from pathlib import Path
import importlib.util


RUNNER = Path(
    "src/research/strategy/"
    "generation3_historical_evaluation_runner.py"
)

RESULT_ROOT = Path(
    "results/strategy_research/generation_3"
)


def _load_module():
    assert RUNNER.exists(), f"missing required runner: {RUNNER}"

    spec = importlib.util.spec_from_file_location(
        "generation3_historical_evaluation_runner",
        RUNNER,
    )
    assert spec is not None
    assert spec.loader is not None

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_generation3_historical_evaluation_runner_exists() -> None:
    assert RUNNER.exists()


def test_runner_exposes_generation3_specific_entry_point() -> None:
    module = _load_module()

    assert hasattr(
        module,
        "run_generation3_historical_evaluation",
    )


def test_runner_binds_exact_corrected_m132_contract_identity() -> None:
    module = _load_module()

    assert (
        module.GENERATION3_CORRECTED_RUNTIME_ADAPTER_CONTRACT_IDENTITY
        == "sha256:18aa16fae464463d20c1959f4802ae37aee4466c30d4b90b75c85280649a32ae"
    )


def test_runner_does_not_reintroduce_stale_scientific_primitive_identity() -> None:
    module = _load_module()

    assert not hasattr(
        module,
        "GENERATION3_SCIENTIFIC_PRIMITIVE_IDENTITY",
    )


def test_runner_binds_exact_position_sizing() -> None:
    module = _load_module()

    assert module.GENERATION3_POSITION_SIZING_MAGNITUDE == "0.001"


def test_runner_binds_exact_timeout() -> None:
    module = _load_module()

    assert module.GENERATION3_TIMEOUT_MAXIMUM_HOLDING_HORIZON == 10
    assert module.GENERATION3_TIMEOUT_UNIT == "bars"


def test_runner_binds_exact_six_cost_scenarios() -> None:
    module = _load_module()

    assert module.GENERATION3_AUTHORIZED_COST_SCENARIOS == (
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    )


def test_runner_requires_direction_qualified_generation3_family() -> None:
    module = _load_module()

    assert (
        module.GENERATION3_AUTHORIZED_STRATEGY_SCOPE
        == "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    )
    assert module.GENERATION3_QUALIFIED_DIRECTION == "SHORT"
    assert module.GENERATION3_QUALIFIED_HYPOTHESIS_COUNT == 5


def test_runner_is_not_an_optimizer() -> None:
    module = _load_module()

    assert module.GENERATION3_OPTIMIZATION_AUTHORIZED is False
    assert module.GENERATION3_PARAMETER_SEARCH_ALLOWED is False


def test_runner_cannot_mutate_frozen_scientific_parameters() -> None:
    module = _load_module()

    assert module.GENERATION3_POSITION_SIZING_MUTATION_ALLOWED is False
    assert module.GENERATION3_TIMEOUT_MUTATION_ALLOWED is False
    assert module.GENERATION3_COST_SCENARIO_REMOVAL_ALLOWED is False


def test_runner_requires_exact_runtime_input_identity_binding() -> None:
    module = _load_module()

    assert module.GENERATION3_RUNTIME_INPUT_IDENTITY_BINDING_REQUIRED is True


def test_runner_does_not_select_broker() -> None:
    module = _load_module()

    assert module.GENERATION3_BROKER_SELECTION_ALLOWED is False
    assert module.GENERATION3_BROKER_SPECIFIC_EXECUTION_AUTHORIZED is False


def test_runner_does_not_authorize_live_execution() -> None:
    module = _load_module()

    assert module.GENERATION3_LIVE_EXECUTION_AUTHORIZED is False


def test_runner_requires_separate_materializer() -> None:
    module = _load_module()

    assert (
        module.GENERATION3_RESULT_MATERIALIZER_REQUIRED
        is True
    )


def test_runner_itself_does_not_write_results() -> None:
    module = _load_module()

    assert module.GENERATION3_RUNNER_RESULT_WRITE_ALLOWED is False


def test_runner_requires_one_shot_execution_semantics() -> None:
    module = _load_module()

    assert module.GENERATION3_ONE_SHOT_EXECUTION_REQUIRED is True
    assert module.GENERATION3_RESULT_OVERWRITE_ALLOWED is False


def test_importing_runner_creates_no_historical_evaluation_result() -> None:
    _load_module()

    historical_result = (
        RESULT_ROOT
        / "historical_evaluation_result.json"
    )
    assert not historical_result.exists()


def test_runtime_execution_remains_uninvoked_at_m74_red_boundary() -> None:
    module = _load_module()

    assert module.GENERATION3_RUNTIME_INVOCATION_AUTHORIZED is False
