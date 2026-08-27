from pathlib import Path
import importlib

LAUNCHER = Path(
    "src/research/strategy/"
    "generation3_historical_evaluation_authorized_launcher.py"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M76 = (
    "sha256:f60e1b5f8d236aea424e42fcd5246235f6724d4354f45f23480b58da20eb93b1"
)

M77 = (
    "sha256:20de2f76dad62794afa6023e535b64a983098d1ea22e982802a94c115680169c"
)

M78 = (
    "sha256:71f86f0e6fbb585dfaaeb24a338bfa6e432f9b669978c694c87941580cb7bf52"
)


def _load():
    assert LAUNCHER.exists(), f"missing launcher: {LAUNCHER}"
    return importlib.import_module(
        "research.strategy."
        "generation3_historical_evaluation_authorized_launcher"
    )


def test_launcher_exists() -> None:
    assert LAUNCHER.exists()


def test_launcher_binds_exact_m76() -> None:
    m = _load()
    assert m.GENERATION3_RUNTIME_IMPLEMENTATION_FREEZE_IDENTITY == M76


def test_launcher_binds_exact_m77() -> None:
    m = _load()
    assert m.GENERATION3_RUNTIME_INPUT_DESTINATION_PREFLIGHT_IDENTITY == M77


def test_launcher_binds_exact_m78() -> None:
    m = _load()
    assert m.GENERATION3_RUNTIME_EXECUTION_AUTHORIZATION_IDENTITY == M78


def test_launcher_uses_frozen_runner_and_materializer() -> None:
    m = _load()

    assert m.GENERATION3_FROZEN_RUNNER_REQUIRED is True
    assert m.GENERATION3_FROZEN_MATERIALIZER_REQUIRED is True


def test_launcher_requires_exact_runtime_input_binding() -> None:
    m = _load()
    assert m.GENERATION3_RUNTIME_INPUT_IDENTITY_BINDING_REQUIRED is True


def test_launcher_is_one_shot_no_overwrite() -> None:
    m = _load()

    assert m.GENERATION3_ONE_SHOT_EXECUTION is True
    assert m.GENERATION3_RESULT_OVERWRITE_ALLOWED is False


def test_launcher_cannot_optimize() -> None:
    m = _load()

    assert m.GENERATION3_OPTIMIZATION_ALLOWED is False
    assert m.GENERATION3_PARAMETER_MUTATION_ALLOWED is False


def test_launcher_cannot_select_broker() -> None:
    m = _load()

    assert m.GENERATION3_BROKER_SELECTION_ALLOWED is False
    assert m.GENERATION3_LIVE_EXECUTION_AUTHORIZED is False


def test_importing_launcher_does_not_execute() -> None:
    _load()
    assert not RESULT.exists()


def test_launcher_exposes_explicit_invocation_entrypoint() -> None:
    m = _load()

    assert callable(
        m.invoke_generation3_historical_evaluation_once
    )


def test_actual_invocation_is_still_separate() -> None:
    m = _load()

    assert m.GENERATION3_ACTUAL_INVOCATION_PERFORMED is False
    assert not RESULT.exists()
