from pathlib import Path
import importlib.util

MATERIALIZER = Path(
    "src/research/strategy/"
    "generation3_historical_evaluation_result_materializer.py"
)

RESULT_ROOT = Path("results/strategy_research/generation_3")


def _load_module():
    assert MATERIALIZER.exists(), (
        f"missing required materializer: {MATERIALIZER}"
    )
    spec = importlib.util.spec_from_file_location(
        "generation3_historical_evaluation_result_materializer",
        MATERIALIZER,
    )
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_generation3_historical_result_materializer_exists() -> None:
    assert MATERIALIZER.exists()


def test_materializer_exposes_generation3_specific_entry_point() -> None:
    module = _load_module()

    assert hasattr(
        module,
        "materialize_generation3_historical_evaluation_result",
    )


def test_materializer_binds_exact_current_m136_authority_identity() -> None:
    module = _load_module()

    assert (
        module.GENERATION3_FRESH_HISTORICAL_RESULT_MATERIALIZER_AUTHORITY_IDENTITY
        == "sha256:81f2e2831f41482acd750e15717e5c8c44bebc37a9551667fea1479ca3e4a6f8"
    )


def test_materializer_does_not_reintroduce_stale_m73_contract_identity() -> None:
    module = _load_module()

    assert not hasattr(
        module,
        "GENERATION3_RUNTIME_ADAPTER_CONTRACT_IDENTITY",
    )


def test_materializer_requires_runner_output() -> None:
    module = _load_module()

    assert module.GENERATION3_RUNNER_OUTPUT_REQUIRED is True


def test_materializer_requires_exact_runtime_input_identity_binding() -> None:
    module = _load_module()

    assert module.GENERATION3_RUNTIME_INPUT_IDENTITY_BINDING_REQUIRED is True


def test_materializer_requires_deterministic_result_schema() -> None:
    module = _load_module()

    assert module.GENERATION3_DETERMINISTIC_RESULT_SCHEMA_REQUIRED is True


def test_materializer_requires_canonical_destination() -> None:
    module = _load_module()

    assert module.GENERATION3_CANONICAL_RESULT_DESTINATION_REQUIRED is True


def test_materializer_requires_one_shot_semantics() -> None:
    module = _load_module()

    assert module.GENERATION3_RESULT_ONE_SHOT is True
    assert module.GENERATION3_RESULT_OVERWRITE_ALLOWED is False


def test_materializer_cannot_optimize() -> None:
    module = _load_module()

    assert module.GENERATION3_OPTIMIZATION_ALLOWED is False


def test_materializer_cannot_mutate_frozen_parameters() -> None:
    module = _load_module()

    assert module.GENERATION3_PARAMETER_MUTATION_ALLOWED is False


def test_materializer_does_not_select_broker() -> None:
    module = _load_module()

    assert module.GENERATION3_BROKER_SELECTION_ALLOWED is False


def test_materializer_does_not_authorize_live_execution() -> None:
    module = _load_module()

    assert module.GENERATION3_LIVE_EXECUTION_AUTHORIZED is False


def test_materializer_remains_uninvoked_at_m75_red_boundary() -> None:
    module = _load_module()

    assert module.GENERATION3_RESULT_MATERIALIZATION_AUTHORIZED is False


def test_importing_materializer_creates_no_historical_evaluation_result() -> None:
    _load_module()

    historical_result = (
        RESULT_ROOT
        / "historical_evaluation_result.json"
    )
    assert not historical_result.exists()


def test_materializer_requires_separate_runtime_authorization() -> None:
    module = _load_module()

    assert (
        module.GENERATION3_RUNTIME_EXECUTION_AUTHORITY_REQUIRED
        is True
    )
