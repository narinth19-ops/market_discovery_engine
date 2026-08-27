from pathlib import Path
import importlib.util

import pytest


LAUNCHER = Path(
    "src/research/strategy/"
    "generation3_historical_evaluation_authorized_launcher.py"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M134 = (
    "sha256:27ac249804b461707bef5040896a0d34"
    "e4aa81d2a978bfea98a2ba42d65fc007"
)

M135 = (
    "sha256:0747efac0715b30f4d05c8e2d63ccd"
    "ba837c2689ae66ba0c18192bf18fe57ee1"
)

M138 = (
    "sha256:b9319cb9787416ef6d588ce37a1282d9"
    "bbfbc1d04cc8e14b98004c8045f2d078"
)

M139 = (
    "sha256:793358790e58db93abcbf76e5a26ef48"
    "86dfe63237d298f3a795b6dc877f4f91"
)

STALE_M76 = (
    "sha256:f60e1b5f8d236aea424e42fcd5246235"
    "f6724d4354f45f23480b58da20eb93b1"
)

STALE_M78 = (
    "sha256:71f86f0e6fbb585dfaaeb24a338bfa6"
    "e432f9b669978c694c87941580cb7bf52"
)


def _load():
    assert LAUNCHER.exists()

    spec = importlib.util.spec_from_file_location(
        "generation3_historical_evaluation_authorized_launcher",
        LAUNCHER,
    )
    assert spec is not None
    assert spec.loader is not None

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_launcher_exists() -> None:
    assert LAUNCHER.exists()


def test_launcher_binds_current_runtime_freeze() -> None:
    m = _load()

    assert (
        m.GENERATION3_CORRECTED_RUNTIME_IMPLEMENTATION_IDENTITY_FREEZE_IDENTITY
        == M134
    )


def test_launcher_binds_current_input_result_preflight() -> None:
    m = _load()

    assert (
        m.GENERATION3_FRESH_RUNTIME_INPUT_AND_RESULT_DESTINATION_PREFLIGHT_IDENTITY
        == M135
    )


def test_launcher_binds_current_materializer_freeze() -> None:
    m = _load()

    assert (
        m.GENERATION3_CORRECTED_HISTORICAL_RESULT_MATERIALIZER_IDENTITY_FREEZE_IDENTITY
        == M138
    )


def test_launcher_binds_current_execution_authority() -> None:
    m = _load()

    assert (
        m.GENERATION3_FRESH_HISTORICAL_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY
        == M139
    )


def test_launcher_does_not_reintroduce_stale_runtime_authority() -> None:
    m = _load()

    values = {
        value
        for value in vars(m).values()
        if isinstance(value, str)
    }

    assert STALE_M76 not in values
    assert STALE_M78 not in values


def test_launcher_uses_direction_qualified_family() -> None:
    m = _load()

    assert (
        m.GENERATION3_AUTHORIZED_STRATEGY_SCOPE
        == "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    )
    assert m.GENERATION3_QUALIFIED_DIRECTION == "SHORT"
    assert m.GENERATION3_QUALIFIED_HYPOTHESIS_COUNT == 5


def test_launcher_requires_exact_runtime_input_binding() -> None:
    m = _load()

    assert m.GENERATION3_RUNTIME_INPUT_IDENTITY_BINDING_REQUIRED is True
    assert m.GENERATION3_RUNTIME_INPUT_MUTATION_ALLOWED is False


def test_launcher_is_one_shot_no_overwrite() -> None:
    m = _load()

    assert m.GENERATION3_ONE_SHOT_EXECUTION_REQUIRED is True
    assert m.GENERATION3_AUTHORIZATION_REUSABLE_AFTER_INVOCATION is False
    assert m.GENERATION3_RESULT_OVERWRITE_ALLOWED is False


def test_launcher_cannot_optimize_or_mutate() -> None:
    m = _load()

    assert m.GENERATION3_OPTIMIZATION_AUTHORIZED is False
    assert m.GENERATION3_PARAMETER_SEARCH_ALLOWED is False
    assert m.GENERATION3_SCIENTIFIC_PARAMETER_MUTATION_ALLOWED is False


def test_launcher_cannot_select_broker_or_live_execute() -> None:
    m = _load()

    assert m.GENERATION3_BROKER_SELECTION_ALLOWED is False
    assert m.GENERATION3_BROKER_SPECIFIC_EXECUTION_AUTHORIZED is False
    assert m.GENERATION3_LIVE_EXECUTION_AUTHORIZED is False


def test_importing_launcher_does_not_execute() -> None:
    m = _load()

    assert m.GENERATION3_ACTUAL_INVOCATION_PERFORMED is False
    assert not RESULT.exists()


def test_launcher_exposes_explicit_invocation_entrypoint() -> None:
    m = _load()

    assert hasattr(
        m,
        "invoke_generation3_historical_evaluation_once",
    )


def test_actual_invocation_is_still_separate() -> None:
    m = _load()

    with pytest.raises(
        RuntimeError,
        match="separate one-shot execution milestone",
    ):
        m.invoke_generation3_historical_evaluation_once()

    assert not RESULT.exists()
